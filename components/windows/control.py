"""Local Windows controls, no admin privileges required."""
import os,sys,msvcrt,subprocess,time,socket
from pathlib import Path
from urllib.request import build_opener,ProxyHandler
root=Path(__file__).resolve().parent.parent
state=root/'state'
url='http://localhost:3000/'
opener=build_opener(ProxyHandler({}))
def running():
    lock=state/'launcher.lock'
    if not lock.exists():return False
    with lock.open('r+b') as f:
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:return True
        msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        return False
def health():
    try:
        with opener.open('http://127.0.0.1:3000/api/server/health/?format=json',timeout=3) as r:
            return r.status==200
    except OSError:return False
def open_ports():
    used=[]
    for port in (3000,5432,26379,26666,8181):
        try:
            with socket.create_connection(('127.0.0.1',port),timeout=.2):used.append(port)
        except OSError:pass
    return used
def fail(msg):
    print(msg, flush=True)
    raise SystemExit(1)
def busy():
    import redis
    r=redis.Redis(host='127.0.0.1',port=26379,socket_timeout=3,decode_responses=True)
    for key in r.smembers('rq:workers'):
        if r.hget(key,'state')=='busy':return True
    return any(r.llen(k) for k in r.smembers('rq:queues'))
cmd=sys.argv[1]
if cmd=='stop':
    if not running():
        if open_ports():fail('未检测到本目录的启动器，有端口占用，请勿强制结束进程。')
        print('CVAT 已关闭。')
        sys.exit()
    if not health():fail('服务尚未就绪，请稍后再试。')
    if busy():fail('后台仍有任务。请等导入或导出完成后再关闭。')
    if '--saved' not in sys.argv and input('请确认已在网页保存，且导入导出全部完成。输入 Y 关闭 CVAT，其他键取消：').strip().lower()!='y':sys.exit()
    if busy():fail('后台仍有任务，请稍后再试。')
    (state/'stop.request').touch()
    print('正在关闭本机 CVAT，请稍候。',flush=True)
    for _ in range(130):
        if not running():
            ports=open_ports()
            if ports:fail('仍有端口占用，请检查日志：'+str(ports))
            print('已关闭 CVAT 和本地服务。')
            sys.exit()
        time.sleep(1)
    fail('停止超时，未强制结束任何进程。请检查 state 日志。')
elif cmd=='start':
    if not (root/'local'/'share.txt').is_file():fail('缺少 local/share.txt。')
    share=Path((root/'local'/'share.txt').read_text('utf-8-sig').strip())
    if not share.is_absolute() or not share.is_dir():fail('请检查 local/share.txt 指向的图片目录。')
    state.mkdir(exist_ok=True)
    proc=None
    if not running():
        if open_ports():fail('启动端口已占用，请检查 3000、5432、26379、26666、8181。')
        si=subprocess.STARTUPINFO()
        si.dwFlags|=subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow=subprocess.SW_HIDE
        with (state/'start.log').open('wb') as out,(state/'start-error.log').open('wb') as err:
            proc=subprocess.Popen([sys.executable,'-E','-B','-u','run-cvat.py'],cwd=root,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NEW_CONSOLE,startupinfo=si)
    print('等待 CVAT 启动，首次启动可能需要几分钟。',flush=True)
    for _ in range(240):
        if proc and proc.poll() is not None:fail('启动失败，请查看 state/start-error.log 和 state/logs/services。')
        if running() and health() and (not proc or b'CVAT is ready' in (state/'start.log').read_bytes()):
            print('已启动 '+url)
            if '--no-browser' not in sys.argv:os.startfile(url)
            sys.exit()
        time.sleep(1)
    fail('启动等待超时，请查看 state 目录中的日志。')
else:
    print('启动器运行：',running(),'  网页健康检查：',health(),'  本机监听端口：',open_ports())
