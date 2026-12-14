import marimo
import uvicorn


server = marimo.create_asgi_app()
server = server.with_app(path="", root="app.py")
app = server.build()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
