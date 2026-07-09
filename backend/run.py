import uvicorn

if __name__ == "__main__":
    print("Starting RAG Community Matchmaker Backend on http://localhost:8000")
    # run app.main:app, allowing reloading during development
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
