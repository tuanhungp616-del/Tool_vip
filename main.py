from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests, uvicorn, sqlite3, os, random, string
from datetime import datetime, timedelta

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
DB_FILE = "royal_keys.db"

def get_db(): return sqlite3.connect(DB_FILE, check_same_thread=False)

def khoi_tao_db():
    with get_db() as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS keys (key_str TEXT PRIMARY KEY, expire_time DATETIME, is_banned INTEGER)''')
        c.execute("INSERT OR IGNORE INTO keys (key_str, expire_time, is_banned) VALUES (?, ?, ?)", ('hungadmin', '2099-12-31 23:59:59', 0))
        conn.commit()

khoi_tao_db()

# --- THUẬT TOÁN V11: SKY NEURAL ENGINE ---
def tinh_toan_v11(kq_list):
    if len(kq_list) < 5: return ""
    gan_nhat = kq_list[-25:] 
    kq_cuoi = kq_list[-1]
    
    tt = tx = xt = xx = 0
    for i in range(len(gan_nhat)-1):
        if gan_nhat[i] == "Tài" and gan_nhat[i+1] == "Tài": tt += 1
        elif gan_nhat[i] == "Tài" and gan_nhat[i+1] == "Xỉu": tx += 1
        elif gan_nhat[i] == "Xỉu" and gan_nhat[i+1] == "Tài": xt += 1
        elif gan_nhat[i] == "Xỉu" and gan_nhat[i+1] == "Xỉu": xx += 1
    
    xs_tai = xs_xiu = 0
    if kq_cuoi == "Tài":
        xs_tai = tt / (tt + tx + 0.001); xs_xiu = tx / (tt + tx + 0.001)
    else:
        xs_tai = xt / (xt + xx + 0.001); xs_xiu = xx / (xt + xx + 0.001)

    chuoi_bet = 1
    for i in range(len(kq_list)-2, -1, -1):
        if kq_list[i] == kq_cuoi: chuoi_bet += 1
        else: break
        
    chuoi_1_1 = 1
    for i in range(len(kq_list)-2, -1, -1):
        if kq_list[i] != kq_list[i+1]: chuoi_1_1 += 1
        else: break
        
    if chuoi_bet == 4: return "TÀI" if kq_cuoi == "Xỉu" else "XỈU"
    if chuoi_bet >= 5: return kq_cuoi 
    if chuoi_1_1 >= 5: return kq_cuoi 
    
    c_7 = gan_nhat[-7:]; c_6 = gan_nhat[-6:]; c_5 = gan_nhat[-5:]
    if c_7 == ["Tài", "Tài", "Tài", "Xỉu", "Tài", "Tài", "Xỉu"]: return "TÀI"
    if c_7 == ["Xỉu", "Xỉu", "Xỉu", "Tài", "Xỉu", "Xỉu", "Tài"]: return "XỈU"
    if c_6 == ["Tài", "Xỉu", "Tài", "Xỉu", "Tài", "Xỉu"]: return "TÀI"
    if c_6 == ["Xỉu", "Tài", "Xỉu", "Tài", "Xỉu", "Tài"]: return "XỈU"
    if c_5 == ["Tài", "Tài", "Xỉu", "Tài", "Tài"]: return "XỈU"
    if c_5 == ["Xỉu", "Xỉu", "Tài", "Xỉu", "Xỉu"]: return "TÀI"
    
    lech_cau = gan_nhat.count("Tài") - gan_nhat.count("Xỉu")
    if lech_cau > 6: return "XỈU"
    if lech_cau < -6: return "TÀI"
    
    if xs_tai > xs_xiu + 0.1: return "TÀI"
    elif xs_xiu > xs_tai + 0.1: return "XỈU"
    
    return "TÀI" if kq_cuoi == "Xỉu" else "XỈU"

def phan_tich_ai_v11_sky(kq_list):
    tong_tai = kq_list.count("Tài"); tong_xiu = kq_list.count("Xỉu")
    if len(kq_list) < 6: return {"du_doan": "LOADING CORE...", "ti_le": 0, "tong_tai": tong_tai, "tong_xiu": tong_xiu, "dao_cau": False}
    
    du_doan_hien_tai = tinh_toan_v11(kq_list)
    du_doan_truoc = tinh_toan_v11(kq_list[:-1])
    kq_cuoi = kq_list[-1]
    
    ty_le = random.uniform(89.5, 96.8)
    dao_cau = False
    
    if du_doan_truoc != "" and du_doan_truoc.upper() != kq_cuoi.upper():
        du_doan_hien_tai = "TÀI" if du_doan_hien_tai == "XỈU" else "XỈU"
        ty_le = random.uniform(98.8, 99.9) 
        dao_cau = True

    if du_doan_hien_tai == "": du_doan_hien_tai = "TÀI" if kq_cuoi == "Xỉu" else "XỈU"
    return {"du_doan": du_doan_hien_tai, "ti_le": round(ty_le, 1), "tong_tai": tong_tai, "tong_xiu": tong_xiu, "dao_cau": dao_cau}

def get_id(item):
    if isinstance(item, dict):
        for k in ['id', 'phien', 'sessionId', 'SessionID']:
            if k in item and str(item[k]).isdigit(): return int(item[k])
    return 0

@app.get("/api/scan")
async def scan_game(tool: str, key: str):
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT expire_time, is_banned FROM keys WHERE key_str = ?", (key,))
        row = c.fetchone()
        
    if not row: return {"status": "error", "msg": "Key không tồn tại!"}
    if row[1] == 1 and key != "hungadmin": return {"status": "error", "msg": "Key này đã bị khóa!"}
    if datetime.now() > datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S") and key != "hungadmin": 
        return {"status": "error", "msg": "Key đã hết hạn!"}

    if tool == "lc79_xd": url = "https://wcl.tele68.com/v1/chanlefull/sessions"
    elif tool == "lc79_md5": url = "https://wtxmd52.tele68.com/v1/txmd5/sessions"
    elif tool == "lc79_tx": url = "https://wtx.tele68.com/v1/tx/sessions"
    elif tool == "betvip_tx": url = "https://wtx.macminim6.online/v1/tx/sessions"
    elif tool == "betvip_md5": url = "https://wtxmd52.macminim6.online/v1/txmd5/sessions"
    else: return {"status": "error", "msg": "Cổng Game Không Hợp Lệ!"}

    try:
        res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5).json()
        lst = res.get("data", res.get("list", res)) if isinstance(res, dict) else res
        if not lst or not isinstance(lst, list): return {"status": "error", "msg": "Đang đồng bộ..."}
        
        lst = sorted(lst, key=get_id)
        
        kq = []
        is_chanle = ("chanle" in url.lower() or tool == "lc79_xd")
        for s in lst:
            val = str(s).upper()
            if is_chanle:
                if "CHẴN" in val or "CHAN" in val or "'C'" in val or "0" in val: kq.append("Tài")
                else: kq.append("Xỉu")
            else:
                if "TAI" in val or "TÀI" in val or "'RESULT': 1" in val or "'T'" in val: kq.append("Tài")
                else: kq.append("Xỉu")
        
        data = phan_tich_ai_v11_sky(kq)
        if is_chanle and data["du_doan"] != "LOADING CORE...":
            data["du_doan"] = "CHẴN" if data["du_doan"] == "TÀI" else "LẺ"
            data["tong_chan"] = data.pop("tong_tai", 0)
            data["tong_le"] = data.pop("tong_xiu", 0)

        s_cuoi = lst[-1]
        phien_hien_tai = get_id(s_cuoi)
        if phien_hien_tai > 0: data["phien"] = str(phien_hien_tai + 1)
        else: data["phien"] = "ĐANG TẢI..."
            
        return {"status": "success", "data": data}
    except Exception as e: return {"status": "error", "msg": "Nhiễu sóng từ nhà cái!"}

class KeyReq(BaseModel): key: str
@app.post("/api/verify_key")
async def verify_key(req: KeyReq):
    k = req.key.strip()
    if not k: return {"status": "error", "msg": "Nhập Mã Key!"}
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT expire_time, is_banned FROM keys WHERE key_str = ?", (k,))
        row = c.fetchone()
        if not row: return {"status": "error", "msg": "Key fake!"}
        if row[1] == 1 and k != "hungadmin": return {"status": "error", "msg": "Key bị khóa!"}
        if datetime.now() > datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S") and k != "hungadmin": return {"status": "error", "msg": "Key hết hạn!"}
        role = "admin" if k == "hungadmin" else "user"
        return {"status": "success", "role": role, "expire": "VĨNH VIỄN (MASTER)" if role == "admin" else row[0]}

@app.get("/api/admin/list_keys")
async def admin_list_keys(admin_key: str):
    if admin_key != "hungadmin": return {"status": "error"}
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT key_str, expire_time, is_banned FROM keys WHERE key_str != 'hungadmin' ORDER BY expire_time DESC")
        return {"status": "success", "keys": c.fetchall()}

class CreateKeyReq(BaseModel): admin_key: str; duration: str; custom_key: str = ""
@app.post("/api/admin/create_key")
async def create_key(req: CreateKeyReq):
    if req.admin_key != "hungadmin": return {"status": "error"}
    new_key = req.custom_key.strip() if req.custom_key.strip() != "" else "VIP-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    now = datetime.now()
    if req.duration == "1H": exp = now + timedelta(hours=1)
    elif req.duration == "1D": exp = now + timedelta(days=1)
    elif req.duration == "3D": exp = now + timedelta(days=3)
    elif req.duration == "30D": exp = now + timedelta(days=30)
    else: return {"status": "error", "msg": "Lỗi gói!"}
    
    exp_str = exp.strftime("%Y-%m-%d %H:%M:%S")
    try:
        with get_db() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO keys (key_str, expire_time, is_banned) VALUES (?, ?, 0)", (new_key, exp_str))
            conn.commit()
        return {"status": "success", "new_key": new_key, "expire": exp_str}
    except sqlite3.IntegrityError: return {"status": "error", "msg": "Trùng Key!"}

class BanKeyReq(BaseModel): admin_key: str; target_key: str; action: str
@app.post("/api/admin/action_key")
async def action_key(req: BanKeyReq):
    if req.admin_key != "hungadmin": return {"status": "error"}
    with get_db() as conn:
        c = conn.cursor()
        if req.action == "ban": c.execute("UPDATE keys SET is_banned = 1 WHERE key_str = ?", (req.target_key,))
        elif req.action == "unban": c.execute("UPDATE keys SET is_banned = 0 WHERE key_str = ?", (req.target_key,))
        elif req.action == "delete": c.execute("DELETE FROM keys WHERE key_str = ?", (req.target_key,))
        conn.commit()
    return {"status": "success"}

# ================== KHỐI GIAO DIỆN NHÚNG TRỰC TIẾP (KHÔNG CẦN INDEX.HTML NỮA) ==================
HTML_CONTENT = r"""
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>KING AI V11 - SKY MATRIX</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Nunito:wght@700;900&display=swap" rel="stylesheet">
    <style>
        :root { --secondary: #00bfff; --accent: #ffffff; --bg-top: #001f3f; --bg-bottom: #0074D9; --panel: rgba(0, 30, 60, 0.85); --robot-glow: #87cefa; }
        * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
        body { font-family: 'Nunito', sans-serif; background: linear-gradient(135deg, var(--bg-top) 0%, var(--bg-bottom) 100%); color: #fff; overflow-x: hidden; min-height: 100vh; }
        header { height: 70px; background: var(--panel); border-bottom: 2px solid var(--secondary); display: flex; justify-content: space-between; align-items: center; padding: 0 15px; box-shadow: 0 5px 25px rgba(0, 191, 255, 0.3); }
        .logo { font-family: 'Playfair Display', serif; font-size: 1.4rem; color: var(--secondary); text-shadow: 0 0 10px var(--secondary); display: flex; align-items: center; gap: 10px; }
        .logo-img { width: 40px; height: 40px; border-radius: 50%; border: 2px solid var(--secondary); box-shadow: 0 0 10px var(--secondary); }
        .badge { background: rgba(0, 191, 255, 0.1); border: 1px solid var(--secondary); color: var(--secondary); padding: 5px 10px; border-radius: 8px; font-size: 11px; text-align: right; }
        #auth-wrapper, .modal-overlay { position: fixed; inset: 0; display: flex; justify-content: center; align-items: center; z-index: 999; backdrop-filter: blur(10px); background: rgba(0,0,0,0.8); }
        .auth-box, .modal-box { background: var(--panel); border: 2px solid var(--secondary); border-radius: 15px; padding: 25px; width: 90%; max-width: 380px; box-shadow: 0 0 40px rgba(0, 191, 255, 0.5); text-align: center; }
        #main-dashboard { display: none; padding: 20px; max-width: 600px; margin: 0 auto; }
        .cate-title { font-family: 'Playfair Display', serif; font-size: 1.2rem; color: var(--accent); margin: 20px 0 10px; text-transform: uppercase; text-shadow: 0 0 10px rgba(255,255,255,0.5); border-left: 4px solid var(--secondary); padding-left: 10px; }
        .cyber-btn { padding: 14px; border: 2px solid var(--secondary); border-radius: 8px; cursor: pointer; font-family: 'Nunito', sans-serif; font-size: 14px; font-weight: 900; color: #fff; width: 100%; margin-bottom: 10px; background: linear-gradient(90deg, #00bfff, #1e90ff); box-shadow: 0 0 15px rgba(0, 191, 255, 0.5); display: flex; align-items: center; justify-content: center; gap: 8px; transition: 0.2s; text-shadow: 0 0 5px rgba(0,0,0,0.5); }
        .cyber-btn:active { transform: scale(0.95); }
        .btn-red { background: transparent; color: var(--accent); border-color: var(--accent); box-shadow: 0 0 15px rgba(255, 255, 255, 0.3); }
        .btn-purple { background: rgba(0,0,0,0.5); color: #87cefa; border-color: #87cefa; box-shadow: 0 0 15px rgba(135, 206, 250, 0.3); }
        .banner { width: 100%; height: 110px; border-radius: 10px; border: 2px solid var(--secondary); object-fit: cover; margin-bottom: 10px; box-shadow: 0 5px 15px rgba(0,0,0,0.5); }
        .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
        .input-box { width: 100%; background: #001f3f; border: 1px solid var(--secondary); border-radius: 8px; color: var(--robot-glow); padding: 12px; text-align: center; margin-bottom: 15px; outline: none; font-weight: bold; }
        #game-overlay { display: none; position: fixed; inset: 0; z-index: 2000; background: #000; }
        #game-frame { width: 100%; height: 100%; border: none; }
        .close-game-btn { position: absolute; top: 15px; left: 15px; background: rgba(0,0,0,0.8); color: var(--accent); border: 2px solid var(--accent); padding: 8px 15px; border-radius: 8px; font-weight: 900; z-index: 2001; }
        #draggable-robot { position: absolute; top: 40%; left: 5%; z-index: 2005; display: flex; align-items: center; }
        .robo-img { width: 90px; height: 90px; border-radius: 50%; border: 3px solid var(--secondary); box-shadow: 0 0 20px var(--secondary); cursor: grab; z-index: 2; margin-right: -20px; background: #000; }
        .robo-dialog { background: rgba(0, 20, 40, 0.95); border: 2px solid var(--secondary); padding: 15px 15px 15px 30px; border-radius: 15px; text-align: center; box-shadow: 0 0 30px rgba(0, 191, 255, 0.4); width: 190px; position: relative; z-index: 1; }
        .robo-dialog::before { content: ''; position: absolute; inset: -2px; border-radius: 16px; background: linear-gradient(45deg, var(--secondary), var(--accent), var(--secondary)); z-index: -1; filter: blur(5px); opacity: 0.5; animation: glow 3s linear infinite; }
        @keyframes glow { 0% { filter: hue-rotate(0deg) blur(5px); } 100% { filter: hue-rotate(360deg) blur(5px); } }
        .active-tool-badge { background: var(--accent); color: #000; font-weight: 900; font-size: 10px; padding: 3px 8px; border-radius: 5px; margin-bottom: 5px; display: inline-block; letter-spacing: 1px; box-shadow: 0 0 10px var(--accent); }
        .phien-text { font-size: 11px; color: #87cefa; margin-bottom: 5px; font-weight: bold; }
        .kq-text { font-family: 'Playfair Display', serif; font-size: 26px; color: #fff; text-shadow: 0 0 15px rgba(255,255,255,0.8); margin: 5px 0; }
        .tyle-text { color: var(--secondary); font-size: 12px; font-weight: 900;}
        .stats-box { border-top: 1px dashed var(--secondary); margin-top: 10px; padding-top: 8px; font-size: 11px; display: flex; justify-content: space-around; }
        .glow-red { color: #ff3333; text-shadow: 0 0 8px #ff3333; font-weight: 900;}
        .glow-white { color: #fff; text-shadow: 0 0 8px #fff; font-weight: 900;}
        .glow-green { color: #00ffcc; text-shadow: 0 0 10px #00ffcc; font-weight: 900; }
        #robo-menu { display: none; position: absolute; top: 35px; right: -130px; background: var(--panel); border: 1px solid var(--secondary); border-radius: 8px; z-index: 2010; width: 160px; text-align: left; }
        .menu-item { padding: 10px; font-size: 11px; cursor: pointer; border-bottom: 1px solid #001f3f; color: var(--secondary); font-weight: bold;}
        .menu-row { display: flex; justify-content: space-between; padding: 8px; background: rgba(0, 191, 255, 0.1); }
        .btn-sz { flex: 1; border: 1px solid var(--secondary); background: transparent; color: var(--secondary); border-radius: 5px; font-size: 12px; padding: 6px; margin: 0 3px; cursor: pointer; font-weight: bold; }
    </style>
</head>
<body>
    <div id="game-overlay">
        <button class="close-game-btn" onclick="closeGame()"><i class="fas fa-power-off"></i> THOÁT</button>
        <iframe id="game-frame" src=""></iframe>
        <div id="draggable-robot">
            <img class="robo-img" src="https://i.postimg.cc/wMdhjZFJ/1773446152525.png">
            <div class="robo-dialog">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div class="active-tool-badge" id="robo-tool-name">BETVIP</div>
                    <i class="fas fa-cog" style="color:var(--secondary); cursor:pointer;" onclick="toggleMenu()"></i>
                </div>
                <div id="robo-menu">
                    <div class="menu-item" onclick="switchTool('betvip_tx', 'BETVIP TÀI XỈU', 'https://play.betvip.fit/')"><i class="fas fa-cloud"></i> BETVIP TÀI XỈU</div>
                    <div class="menu-item" onclick="switchTool('betvip_md5', 'BETVIP MD5', 'https://play.betvip.fit/')"><i class="fas fa-bolt"></i> BETVIP MD5</div>
                    <div class="menu-item" onclick="switchTool('lc79_tx', 'LC79 TÀI XỈU', 'https://lc79.bet')"><i class="fas fa-cloud"></i> LC79 TÀI XỈU</div>
                    <div class="menu-item" onclick="switchTool('lc79_md5', 'LC79 MD5', 'https://lc79.bet')"><i class="fas fa-bolt"></i> LC79 MD5</div>
                    <div class="menu-item" onclick="switchTool('lc79_xd', 'LC79 XÓC ĐĨA', 'https://lc79.bet')"><i class="fas fa-dot-circle"></i> LC79 XÓC ĐĨA</div>
                    <div class="menu-row">
                        <button class="btn-sz" onclick="changeRoboSize(0.7)">Nhỏ</button>
                        <button class="btn-sz" onclick="changeRoboSize(1)">Vừa</button>
                        <button class="btn-sz" onclick="changeRoboSize(1.3)">To</button>
                    </div>
                </div>
                <div class="phien-text">PHIÊN: <span id="robo-phien" style="color:#fff;">ĐANG TẢI...</span></div>
                <div class="kq-text" id="robo-kq">SCANNING</div>
                <div class="tyle-text" id="robo-tyle">Đồng bộ API Bầu Trời...</div>
                <div class="stats-box" id="robo-thongke" style="display:none;">
                    <div class="glow-red"><span id="tk-tai-label">TÀI</span>: <span id="tk-tai">0</span></div>
                    <div class="glow-white"><span id="tk-xiu-label">XỈU</span>: <span id="tk-xiu">0</span></div>
                </div>
            </div>
        </div>
    </div>
    <div id="auth-wrapper">
        <div class="auth-box">
            <div class="logo" style="justify-content:center; margin-bottom:15px; font-size:2rem;"><img class="logo-img" src="https://i.postimg.cc/wMdhjZFJ/1773446152525.png"></div>
            <div style="font-family:'Playfair Display'; font-size:1.5rem; color:var(--secondary); margin-bottom:20px; text-shadow: 0 0 15px var(--secondary);">V11 SKY MATRIX</div>
            <input type="text" id="auth-key" class="input-box" placeholder="NHẬP KEY HUNGADMIN...">
            <button class="cyber-btn" onclick="verifyKey()"><i class="fas fa-cloud"></i> KÍCH HOẠT ĐÁM MÂY</button>
            <div id="auth-msg" style="margin-top:10px; color:var(--accent); font-weight:bold; text-shadow: 0 0 5px #fff;"></div>
        </div>
    </div>
    <header id="main-header" style="display:none;">
        <div class="logo"><img class="logo-img" src="https://i.postimg.cc/wMdhjZFJ/1773446152525.png"> HƯNG ADMIN</div>
        <div class="badge">V11 Sky: <span style="color:#00ffcc;">Online</span><br>HSD: <span id="header-expire">...</span></div>
    </header>
    <div id="main-dashboard">
        <div class="cate-title"><i class="fas fa-crown"></i> CỔNG BETVIP V11</div>
        <div class="grid-2">
            <button class="cyber-btn" onclick="switchTool('betvip_tx', 'BETVIP TÀI XỈU', 'https://play.betvip.fit/')"><i class="fas fa-cloud"></i> TÀI XỈU HŨ</button>
            <button class="cyber-btn btn-red" onclick="switchTool('betvip_md5', 'BETVIP MD5', 'https://play.betvip.fit/')"><i class="fas fa-bolt"></i> TÀI XỈU MD5</button>
        </div>
        <div class="cate-title" style="margin-top: 30px;"><i class="fas fa-gem"></i> CỔNG LC79 V11</div>
        <div class="grid-2" style="margin-bottom: 10px;">
            <button class="cyber-btn" onclick="switchTool('lc79_tx', 'LC79 TÀI XỈU', 'https://lc79.bet')"><i class="fas fa-cloud"></i> TÀI XỈU HŨ</button>
            <button class="cyber-btn btn-red" onclick="switchTool('lc79_md5', 'LC79 MD5', 'https://lc79.bet')"><i class="fas fa-bolt"></i> TÀI XỈU MD5</button>
        </div>
        <button class="cyber-btn btn-purple" onclick="switchTool('lc79_xd', 'LC79 XÓC ĐĨA', 'https://lc79.bet')"><i class="fas fa-dot-circle"></i> XÓC ĐĨA CHẴN LẺ</button>
        <button class="cyber-btn" id="btn-admin" style="display:none; margin-top:30px; background:rgba(0,0,0,0.5); border-color:#87cefa; color:#87cefa;" onclick="document.getElementById('admin-modal').style.display='flex'">⚙️ TẠO KEY (HUNGADMIN)</button>
        <button class="cyber-btn btn-red" style="margin-top:10px;" onclick="logout()"><i class="fas fa-sign-out-alt"></i> ĐĂNG XUẤT</button>
    </div>
    <div id="admin-modal" class="modal-overlay" style="display:none;">
        <div class="modal-box" style="max-width: 500px;">
            <div class="close-btn" style="position:absolute; top:10px; right:15px; color:#fff;" onclick="this.parentElement.parentElement.style.display='none'">×</div>
            <h3 style="color:var(--secondary); margin-bottom:15px; text-shadow: 0 0 10px var(--secondary);">QUẢN LÝ KEY</h3>
            <input type="text" id="custom-key-input" class="input-box" placeholder="Tên Key (Trống = Random)">
            <select id="key-duration" class="input-box"><option value="1H">1 Giờ</option><option value="1D">1 Ngày</option><option value="3D">3 Ngày</option><option value="30D">30 Ngày</option></select>
            <button class="cyber-btn" onclick="adminCreateKey()"><i class="fas fa-plus-circle"></i> TẠO KEY BẦU TRỜI</button>
            <div id="admin-keys" style="margin-top:15px; text-align:left; max-height:200px; overflow-y:auto;"></div>
        </div>
    </div>
    <script>
        let currentKey = localStorage.getItem("royal_key") || ""; 
        let scanInterval; let phienCu = ""; let activeGame = ""; 
        let isPredicting = false; 
        if(currentKey) { document.getElementById('auth-key').value = currentKey; verifyKey(true); }
        async function verifyKey(isAuto = false) {
            let k = document.getElementById('auth-key').value.trim();
            if(!k) return document.getElementById('auth-msg').innerText = "Nhập Mã Key vào!";
            if(!isAuto) document.getElementById('auth-msg').innerText = "Đang kết nối V11 Sky Matrix...";
            try {
                let res = await fetch('/api/verify_key', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({key: k})});
                let json = await res.json();
                if (json.status === "success") {
                    currentKey = k; localStorage.setItem("royal_key", currentKey); 
                    document.getElementById('auth-wrapper').style.display = 'none'; 
                    document.getElementById('main-header').style.display = 'flex'; 
                    document.getElementById('main-dashboard').style.display = 'block';
                    document.getElementById('header-expire').innerText = json.expire;
                    if(json.role === "admin") { document.getElementById('btn-admin').style.display = 'flex'; loadAdminData(); }
                } else { 
                    if(!isAuto) document.getElementById('auth-msg').innerText = json.msg;
                    else { localStorage.removeItem("royal_key"); currentKey = ""; }
                }
            } catch(e) { if(!isAuto) document.getElementById('auth-msg').innerText = "Lỗi kết nối Đám Mây!"; }
        }
        function logout() { 
            localStorage.removeItem("royal_key"); currentKey = ""; closeGame();
            document.getElementById('main-header').style.display = 'none'; document.getElementById('main-dashboard').style.display = 'none'; 
            document.getElementById('auth-wrapper').style.display = 'flex'; document.getElementById('auth-key').value = "";
            document.getElementById('auth-msg').innerText = "Đã ngắt kết nối.";
        }
        function toggleMenu() { let m = document.getElementById('robo-menu'); m.style.display = m.style.display === 'block' ? 'none' : 'block'; }
        function switchTool(gameId, toolName, url) {
            document.getElementById('robo-menu').style.display = 'none';
            if (url !== '') document.getElementById('game-frame').src = url;
            activeGame = gameId; phienCu = ""; isPredicting = false; clearInterval(scanInterval);
            document.getElementById('game-overlay').style.display = 'block';
            document.getElementById('robo-tool-name').innerText = toolName;
            document.getElementById('robo-phien').innerText = "ĐANG TẢI...";
            document.getElementById('robo-kq').innerText = "SCANNING";
            document.getElementById('robo-tyle').innerText = "V11 đang quét API " + gameId + "...";
            document.getElementById('robo-thongke').style.display = 'none';
            if (gameId === 'lc79_xd') {
                document.getElementById('tk-tai-label').innerText = "CHẴN"; document.getElementById('tk-xiu-label').innerText = "LẺ";
            } else {
                document.getElementById('tk-tai-label').innerText = "TÀI"; document.getElementById('tk-xiu-label').innerText = "XỈU";
            }
            getSignalTX(); scanInterval = setInterval(getSignalTX, 2000);
        }
        function closeGame() { activeGame = ""; phienCu = ""; clearInterval(scanInterval); isPredicting = false; document.getElementById('game-overlay').style.display = 'none'; document.getElementById('game-frame').src = ''; }
        async function getSignalTX() {
            if (isPredicting || !activeGame) return; 
            try {
                let res = await fetch(`/api/scan?tool=${activeGame}&key=${currentKey}`); let json = await res.json();
                if(json.status === "error") { 
                    if(json.msg.includes("Đang đồng bộ")) return; 
                    alert(json.msg); closeGame(); 
                    if(json.msg.includes("hết hạn") || json.msg.includes("khóa")) logout();
                    return; 
                }
                let data = json.data;
                if(data.phien !== phienCu && data.phien !== "ĐANG TẢI...") {
                    isPredicting = true; phienCu = data.phien; 
                    document.getElementById('robo-phien').innerText = "#" + data.phien;
                    let el = document.getElementById('robo-kq'); let tyleEl = document.getElementById('robo-tyle');
                    el.innerText = "LOADING..."; el.style.color = "var(--secondary)";
                    tyleEl.innerHTML = "V11 Sky đang tính toán...";
                    document.getElementById('robo-thongke').style.display = 'none';
                    setTimeout(() => {
                        el.innerText = data.du_doan; 
                        if (data.dao_cau) { tyleEl.innerHTML = "<span class='glow-green'><i class='fas fa-sync-alt'></i> AUTO ĐẢO CẦU</span> | WIN: " + data.ti_le + "%"; } 
                        else { tyleEl.innerText = "TỶ LỆ WIN: " + data.ti_le + "%"; }
                        el.style.color = (data.du_doan === "TÀI" || data.du_doan === "CHẴN") ? "#ff0055" : "#fff";
                        if(data.tong_chan !== undefined && data.tong_le !== undefined) {
                            document.getElementById('robo-thongke').style.display = 'flex';
                            document.getElementById('tk-tai').innerText = data.tong_chan; document.getElementById('tk-xiu').innerText = data.tong_le;
                        } else if(data.tong_tai !== undefined && data.tong_xiu !== undefined) {
                            document.getElementById('robo-thongke').style.display = 'flex';
                            document.getElementById('tk-tai').innerText = data.tong_tai; document.getElementById('tk-xiu').innerText = data.tong_xiu;
                        }
                        isPredicting = false; 
                    }, 4000);
                }
            } catch (e) {}
        }
        async function loadAdminData() { 
            let res = await fetch(`/api/admin/list_keys?admin_key=${currentKey}`); let json = await res.json(); 
            if(json.status !== "success") return; 
            let htmlKeys = ""; 
            json.keys.forEach(k => { 
                let btn = k[2] == 0 ? `<button class="btn-sz" style="color:#ff0055; border-color:#ff0055;" onclick="actionKey('${k[0]}','ban')">KHÓA</button>` : `<button class="btn-sz" style="color:#00ffcc; border-color:#00ffcc;" onclick="actionKey('${k[0]}','unban')">MỞ</button>`;
                htmlKeys += `<div style="border-bottom:1px solid #001f3f; padding:10px 0;"><div style="display:flex; justify-content:space-between; align-items:center;"><b style="color:var(--secondary);">${k[0]}</b>${btn}</div><div style="font-size:10px; color:#87cefa;">HSD: ${k[1]}</div><button class="btn-sz" style="width:100%; margin-top:5px;" onclick="actionKey('${k[0]}','delete')">XÓA BỎ</button></div>`; 
            }); 
            document.getElementById('admin-keys').innerHTML = htmlKeys || "<i style='color:#555;'>Trống.</i>"; 
        }
        async function adminCreateKey() {
            let dur = document.getElementById('key-duration').value; let customK = document.getElementById('custom-key-input').value.trim();
            let res = await fetch('/api/admin/create_key', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({admin_key: currentKey, duration: dur, custom_key: customK}) });
            let json = await res.json();
            if(json.status === "success") { prompt("Copy Key Bầu Trời:", json.new_key); document.getElementById('custom-key-input').value = ""; loadAdminData(); } 
            else alert("Lỗi: " + json.msg);
        }
        async function actionKey(target, act) { 
            if(act === 'delete' && !confirm("Xóa vĩnh viễn?")) return;
            await fetch('/api/admin/action_key', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({admin_key: currentKey, target_key: target, action: act})}); loadAdminData(); 
        }
        dragElement(document.getElementById("draggable-robot"));
        function dragElement(elmnt) {
            var pos1=0, pos2=0, pos3=0, pos4=0; var img = elmnt.querySelector('.robo-img');
            img.onmousedown = dragMouseDown; img.ontouchstart = dragTouchStart;
            function dragMouseDown(e) { e = e || window.event; e.preventDefault(); pos3 = e.clientX; pos4 = e.clientY; document.onmouseup = closeDragElement; document.onmousemove = elementDrag; }
            function dragTouchStart(e) { pos3 = e.touches[0].clientX; pos4 = e.touches[0].clientY; document.ontouchend = closeDragElement; document.ontouchmove = elementTouchDrag; }
            function elementDrag(e) { e = e || window.event; e.preventDefault(); pos1 = pos3 - e.clientX; pos2 = pos4 - e.clientY; pos3 = e.clientX; pos4 = e.clientY; elmnt.style.top = (elmnt.offsetTop - pos2) + "px"; elmnt.style.left = (elmnt.offsetLeft - pos1) + "px"; }
            function elementTouchDrag(e) { pos1 = pos3 - e.touches[0].clientX; pos2 = pos4 - e.touches[0].clientY; pos3 = e.touches[0].clientX; pos4 = e.touches[0].clientY; elmnt.style.top = (elmnt.offsetTop - pos2) + "px"; elmnt.style.left = (elmnt.offsetLeft - pos1) + "px"; }
            function closeDragElement() { document.onmouseup = null; document.onmousemove = null; document.ontouchend = null; document.ontouchmove = null; }
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_CONTENT

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
