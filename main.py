from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

# ================= BANCO SIMPLES (MEMÓRIA) =================
usuarios = {}
transacoes = []
notificacoes = {}

# ================= SCHEMAS =================
class Usuario(BaseModel):
    nome: str
    senha: str
    saldo: float = 0

class Login(BaseModel):
    nome: str
    senha: str

class Pix(BaseModel):
    de: str
    para: str
    valor: float

# ================= FUNÇÕES =================
def notificar(user, msg):
    if user not in notificacoes:
        notificacoes[user] = []

    notificacoes[user].append({
        "msg": msg,
        "hora": str(datetime.utcnow())
    })

# ================= ROTAS =================

@app.get("/")
def home():
    return {"msg": "Nagax BANK ONLINE 🚀"}

# ================= CRIAR CONTA =================
@app.post("/criar-conta")
def criar(u: Usuario):
    if u.nome in usuarios:
        raise HTTPException(400, "Usuário já existe")

    usuarios[u.nome] = {
        "senha": u.senha,
        "saldo": u.saldo,
        "kyc": 0
    }

    return {"msg": "Conta criada"}

# ================= LOGIN =================
@app.post("/login")
def login(d: Login):
    user = usuarios.get(d.nome)

    if not user or user["senha"] != d.senha:
        raise HTTPException(401, "Login inválido")

    return {"msg": "Login OK", "usuario": d.nome}

# ================= KYC SIMPLES =================
@app.post("/kyc/{nome}")
def kyc(nome: str):
    user = usuarios.get(nome)

    if not user:
        raise HTTPException(404, "Usuário não encontrado")

    user["kyc"] = 1
    notificar(nome, "KYC aprovado")

    return {"msg": "KYC aprovado"}

# ================= PIX =================
@app.post("/pix")
def pix(p: Pix):
    de = usuarios.get(p.de)
    para = usuarios.get(p.para)

    if not de or not para:
        raise HTTPException(404, "Usuário não encontrado")

    if de["kyc"] != 1:
        raise HTTPException(403, "Faça KYC antes")

    if de["saldo"] < p.valor:
        raise HTTPException(400, "Saldo insuficiente")

    # transferência
    de["saldo"] -= p.valor
    para["saldo"] += p.valor

    transacoes.append({
        "de": p.de,
        "para": p.para,
        "valor": p.valor,
        "hora": str(datetime.utcnow())
    })

    notificar(p.de, f"Enviado R$ {p.valor}")
    notificar(p.para, f"Recebido R$ {p.valor}")

    return {"ok": True}

# ================= DASHBOARD =================
@app.get("/dashboard")
def dashboard():
    return {
        "usuarios": len(usuarios),
        "transacoes": len(transacoes),
        "volume": sum(t["valor"] for t in transacoes)
    }

# ================= NOTIFICAÇÕES =================
@app.get("/notificacoes/{nome}")
def get_not(nome: str):
    return notificacoes.get(nome, [])

# ================= FEED =================
@app.get("/feed")
def feed():
    return transacoes[-10:]
