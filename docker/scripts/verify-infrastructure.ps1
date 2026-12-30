$ErrorActionPreference = 'Stop'
if ((Get-Location).Path -ne (Resolve-Path "$PSScriptRoot/../..").Path) { throw 'Run from project root' }
if ($env:COMPOSE_PROJECT_NAME -and $env:COMPOSE_PROJECT_NAME -ne 'forma') { throw 'Development only' }
$probe = @'
import socket, smtplib, uuid, urllib.request, json, time
for host, port in [('db',5432),('redis',6379)]:
    with socket.create_connection((host,port),timeout=4) as s:
        if host=='redis':
            s.sendall(b'PING\r\n')
            if s.recv(64)!=b'+PONG\r\n': raise RuntimeError(host)
        print(host,port,'OK')
import sys
if sys.argv[1]=='beat': exit()
subject='FORMA-'+uuid.uuid4().hex
with smtplib.SMTP('mailpit',1025,timeout=5) as smtp:
    address='probe'+chr(64)+'example.invalid'
    smtp.sendmail(address,address,'Subject: '+subject+'\r\n\r\nF0b')
for _ in range(10):
    with urllib.request.urlopen('http://mailpit:8025/api/v1/search?query='+subject,timeout=5) as res:
        if json.load(res)['total']>0:
            print('SMTP delivery OK')
            break
    time.sleep(.3)
else: raise RuntimeError('mailpit')
'@
foreach ($service in 'backend','worker','beat') {
    $probe | docker compose -p forma run --rm -T --no-deps --name "forma-probe-$service" --entrypoint python $service - $service
    if ($LASTEXITCODE) { throw $service }
}
$db = docker inspect -f '{{.NetworkSettings.Networks.forma_data.IPAddress}}' (docker compose -p forma ps -q db)
$redis = docker inspect -f '{{.NetworkSettings.Networks.forma_data.IPAddress}}' (docker compose -p forma ps -q redis)
$mail = docker inspect -f '{{.NetworkSettings.Networks.forma_mail.IPAddress}}' (docker compose -p forma ps -q mailpit)
$backend = docker inspect -f '{{.NetworkSettings.Networks.forma_app.IPAddress}}' (docker compose -p forma ps -q backend)
if (!$db -or !$redis -or !$mail -or !$backend) { throw 'Missing data addresses' }
@'
const dns = require('node:dns').promises;
const net = require('node:net');
(async () => {
  async function checkBackend() {
    const address = await dns.lookup('backend', {family: 4})
    if (address.address !== process.argv[5]) throw Error('Wrong backend address')
  }
  await checkBackend()
  for (const name of ['db','redis','mailpit']) {
    try { await dns.lookup(name); throw Error('unexpected DNS: '+name) }
    catch (e) {
      if (e.code === 'ENOTFOUND') continue
      if (e.code !== 'EAI_AGAIN') throw e
      // Docker may forward unknown names to an unavailable upstream resolver.
      console.log(name, e.code, 'checking internal DNS and repeating lookup')
      await checkBackend()
      try { await dns.lookup(name); throw Error('unexpected DNS: '+name) }
      catch (retry) { if (!['ENOTFOUND','EAI_AGAIN'].includes(retry.code)) throw retry }
    }
  }
  console.log('Frontend DNS isolation OK')
  for (const [host, port] of [[process.argv[2],5432],[process.argv[3],6379],[process.argv[4],1025]]) {
    if (!net.isIPv4(host)) throw Error('Invalid IP')
    await new Promise((resolve, reject) => {
      const sock = net.createConnection({host, port, timeout: 2000})
      sock.on('connect', () => { sock.destroy(); reject(Error('Reachable data port')) })
      sock.on('timeout', () => { sock.destroy(); resolve() })
      sock.on('error', err => ['EHOSTUNREACH','ENETUNREACH','ECONNREFUSED','ETIMEDOUT'].includes(err.code) ? resolve() : reject(err))
    })
    console.log('Frontend direct IP blocked', port)
  }
})()
'@ | docker compose -p forma run --rm -T --no-deps --entrypoint node frontend - $db $redis $mail $backend
if ($LASTEXITCODE) { throw 'frontend' }
