# -*- coding: utf-8 -*-
import os
import time

import config
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from pipeline_rag import PipelineRAG

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

pipeline = PipelineRAG()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "pdf_path": "",
            "question": "",
            "answer": None,
            "chunks": [],
            "n_chunks": None,
            "error": None,
        },
    )


@app.post("/upload", response_class=HTMLResponse)
async def upload_pdf(request: Request, file: UploadFile = File(...)):
    error = None
    saved_path = ""

    try:
        if not file.filename:
            raise ValueError("Aucun fichier reçu.")
        if not file.filename.lower().endswith(".pdf"):
            raise ValueError("Merci d'uploader un fichier .pdf")

        safe_name = os.path.basename(file.filename).replace(" ", "_")
        saved_path = os.path.join(UPLOAD_DIR, f"{int(time.time())}_{safe_name}")

        content = await file.read()
        with open(saved_path, "wb") as f:
            f.write(content)

    except Exception as e:
        error = str(e)

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "pdf_path": saved_path,
            "question": "",
            "answer": None,
            "chunks": [],
            "n_chunks": None,
            "error": error,
        },
    )


@app.post("/ask", response_class=HTMLResponse)
def ask(request: Request, pdf_path: str = Form(...), question: str = Form(...), show_chunks: str = Form("on")):
    pdf_path = (pdf_path or "").strip()
    question = (question or "").strip()

    error = None
    answer = None
    chunks_out = []
    n_chunks = None

    try:
        if not pdf_path:
            raise ValueError("Tu dois d'abord uploader un PDF.")
        if not os.path.exists(pdf_path):
            raise ValueError(f"PDF introuvable: {pdf_path}")
        if not question:
            raise ValueError("Question vide.")

        resultat = pipeline.poser_question(
            chemin_pdf=pdf_path,
            question=question,
            top_k=config.N_TOP_RESULTATS,
            taille_chunk=config.TAILLE_CHUNK,
            chevauchement_chunk=config.CHEVAUCHEMENT_CHUNK,
            alpha_hybride=config.ALPHA_HYBRIDE,
        )

        answer = resultat["answer"]
        n_chunks = resultat["n_chunks"]
        results = resultat["results"]

        if show_chunks == "on":
            for r in results:
                chunks_out.append(
                    {
                        "page": r["page"],
                        "chunk_id": r["chunk_id"],
                        "score": f"{r['score']:.3f}",
                        "score_vec": f"{r['score_vec']:.3f}",
                        "score_bm25": f"{r['score_bm25']:.3f}",
                        "text": r["text"],
                    }
                )

    except Exception as e:
        error = str(e)

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "pdf_path": pdf_path,
            "question": question,
            "answer": answer,
            "chunks": chunks_out,
            "n_chunks": n_chunks,
            "error": error,
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app_fastapi:app", host=config.HOST, port=config.PORT, reload=True)
