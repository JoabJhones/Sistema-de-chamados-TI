from app import socketio, app

if __name__ == '__main__':
    print("Iniciando o servidor de chat para chamados de TI...")
    print("Acesse http://localhost:5000 no seu navegador")
    socketio.run(app, debug=True, host='0.0.0.0')