"""Run one stage, resuming completed checkpoints and paired trials."""
import argparse
import subprocess
import sys

def run(*args):
    print('Running',*args,flush=True)
    subprocess.run([sys.executable,'-u',*args],check=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--smoke',action='store_true')
    cli.add_argument('--prepared',action='store_true')
    args=cli.parse_args()
    run('-m','unittest','discover','-s','tests')
    if not args.prepared:
        run('setup_data.py')
        if not args.smoke:
            run('fetch_v2.py')
    flag=['--smoke'] if args.smoke else []
    run('experiment.py','--all',*flag)
    run('assess.py',*flag)
    run('v2_report.py','smoke' if args.smoke else 'main')
