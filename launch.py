"""Local Windows launcher. Wait for the warehouse before opening the browser."""
import os, threading, webbrowser
from app import app,init
from waitress import serve
from waitress.server import create_server
if __name__=='__main__':
    init()
    port=int(os.environ.get('PORT','8080'))
    server=create_server(app,host='127.0.0.1',port=port)
    url=f'http://127.0.0.1:{port}'
    print('Dashboard ready at',url,flush=True)
    threading.Timer(1,webbrowser.open,args=(url,)).start()
    server.run()
