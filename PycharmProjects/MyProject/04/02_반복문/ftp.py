import os

help_mess = """
Commands:
ls dir  quit  help
"""
def help():
    print(help_mess)

def ls():
    os.system('ls -l')

def err():
    print('[FAIL] ?Invalid command')

while True:
    CMD = input('ftp> ')
    if CMD == 'help':
        help()
    elif CMD == 'ls' or CMD== 'dir':
        ls()
    elif CMD == 'quit':
        break
    else:
        err()
