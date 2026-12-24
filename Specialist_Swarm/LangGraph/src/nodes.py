import csv
import json
from collections import defaultdict
from langchain_ollama import ChatOllama


def dataset_statistics(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        rows = list(reader)
    result = {'rows': len(rows), 'columns': columns, 'missing': {}, 'numeric': {}}
    for col in columns:
        values = [r.get(col) for r in rows]
        present = [v for v in values if v is not None and v.strip()]
        result['missing'][col] = len(values) - len(present)
        try:
            nums = [float(v) for v in present]
            if nums:
                result['numeric'][col] = {'sum': sum(nums), 'mean': sum(nums)/len(nums), 'min': min(nums), 'max': max(nums)}
        except ValueError:
            pass
    return result


def make_nodes(model='qwen2.5:3b'):
    llm = ChatOllama(model=model, temperature=0)
    def ask(role, prompt):
        return llm.invoke([('system', role), ('human', prompt)]).content

    def supervisor(s):
        if not s.get('analysis'):
            nxt = 'Data_Analyst'
        elif s.get('status') == 'approved' or s.get('status') == 'failed':
            nxt = 'FINISH'
        elif s.get('status') == 'rejected' or not s.get('report'):
            nxt = 'Report_Writer'
        else:
            nxt = 'Quality_Reviewer'
        return {'next_step': nxt}

    def analyst(s):
        stats = json.dumps(dataset_statistics(s['dataset']), indent=2)
        analysis = ask('You are a data analyst. Use only supplied statistics. Do not invent findings.', f"Task: {s['task']}\nStatistics: {stats}")
        return {'statistics': stats, 'analysis': analysis}

    def writer(s):
        report = ask('You are a report writer. Write a concise report grounded in the statistics. Address reviewer feedback and distinguish facts from recommendations.', f"Task: {s['task']}\nStatistics: {s['statistics']}\nAnalysis: {s['analysis']}\nPrevious approved report (context only): {s.get('previous_report','')}\nCurrent draft: {s.get('report','')}\nFeedback: {s.get('feedback','')}")
        return {'report': report, 'status': 'pending', 'attempts': s.get('attempts',0)+1}

    def reviewer(s):
        review = ask('You are a quality reviewer. Check accuracy against statistics and task coverage. Start with exactly APPROVED or REJECTED on its own line, followed by reasons.', f"Task: {s['task']}\nStatistics: {s['statistics']}\nReport: {s['report']}")
        approved = review.strip().splitlines()[0].strip().upper() == 'APPROVED' if review.strip() else False
        status = 'approved' if approved else ('failed' if s['attempts'] >= 3 else 'rejected')
        return {'feedback': review, 'status': status}
    return supervisor, analyst, writer, reviewer
