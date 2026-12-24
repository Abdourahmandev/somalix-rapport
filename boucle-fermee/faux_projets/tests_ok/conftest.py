import time, pathlib
pathlib.Path(__file__).with_name('EXECUTIONS.log').open('a').write(f'{time.time()}\n')
