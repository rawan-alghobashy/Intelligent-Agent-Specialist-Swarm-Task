import argparse
from pathlib import Path
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from state import AgentState
from nodes import make_nodes

ROOT = Path(__file__).resolve().parents[2]

def build_graph(checkpointer, model):
    supervisor, analyst, writer, reviewer = make_nodes(model)
    graph = StateGraph(AgentState)
    for name, node in [('Supervisor', supervisor), ('Data_Analyst', analyst), ('Report_Writer', writer), ('Quality_Reviewer', reviewer)]:
        graph.add_node(name, node)
    graph.add_edge(START, 'Supervisor')
    graph.add_conditional_edges('Supervisor', lambda s: s['next_step'], {'Data_Analyst':'Data_Analyst','Report_Writer':'Report_Writer','Quality_Reviewer':'Quality_Reviewer','FINISH':END})
    for name in ['Data_Analyst','Report_Writer','Quality_Reviewer']:
        graph.add_edge(name, 'Supervisor')
    return graph.compile(checkpointer=checkpointer)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--thread', default='lab8')
    p.add_argument('--model', default='qwen2.5:3b')
    p.add_argument('--dataset', type=Path, default=ROOT/'data/sales.csv')
    p.add_argument('--task')
    args = p.parse_args()
    task = args.task or input('Task: ')
    if not task.strip():
        p.error('Task cannot be empty')
    if not args.dataset.is_file():
        p.error('Dataset not found')
    output = ROOT/'results'
    output.mkdir(exist_ok=True)
    config = {'configurable': {'thread_id': args.thread}, 'recursion_limit': 30}
    with SqliteSaver.from_conn_string(str(output/'memory.sqlite')) as saver:
        graph = build_graph(saver, args.model)
        old = graph.get_state(config).values or {}
        previous = old.get('report','') if old.get('status') == 'approved' else old.get('previous_report','')
        initial = {'task':task,'dataset':str(args.dataset.resolve()),'statistics':'','analysis':'','report':'','feedback':'','status':'pending','attempts':0,'previous_report':previous,'next_step':''}
        with (output/'latest_run.log').open('w',encoding='utf-8') as log:
            def emit(msg):
                print(msg, flush=True)
                log.write(msg+'\n'); log.flush()
            emit(f'Task: {task}\nThread: {args.thread}\nRestored previous approved report: {bool(previous)}')
            for event in graph.stream(initial, config, stream_mode='updates'):
                for name, update in event.items():
                    emit(f'[{name}] {update}')
            final = graph.get_state(config).values
            emit('Final status: '+final['status'])
            if final['status'] == 'approved':
                (output/'approved_report.md').write_text(final['report'],encoding='utf-8')
                emit('Approved report saved.')
            else:
                emit('Review limit reached; no new approved report saved.')
                raise SystemExit(1)

if __name__ == '__main__':
    main()
