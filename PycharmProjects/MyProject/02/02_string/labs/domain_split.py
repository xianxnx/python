# url = input('address: ')
url = 'http://www.naver.com/edit/page/7022'
print(url)

# print(f"domain: {url.split('/')[2].split('.')[-1]}")

FQDN = url.split('/')[2]
FQDN_LAST = FQDN.split('.')[-1]
print(f'domain : {FQDN_LAST}')
