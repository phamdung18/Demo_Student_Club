import bcrypt 
import jwt 
from datetime import datetime , timedelta
from core.config import ACCESS_TOKEN_EXPIRE_MINUTES , SECRET_KEY , ALGORITHM
def hash_password(password : str) -> str:          # băm mật khẩu
    salt = bcrypt.gensalt()
    hased = bcrypt.hashpw(password.encode(),salt)
    return hased.decode()

#kiểm tra mật khẩu khi đăng nhập 
def verify_password(password : str , hash_password: str) -> bool : 
    return bcrypt.checkpw(password.encode() , hash_password.encode())

# tạo token 
def create_access_token(data:dict) -> str :  
    payload = data.copy()             # lấy dữ liệu
    expire = datetime.utcnow() + timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)       # tính thời gian tồn tại của token 
    payload.update({
        "exp":expire
    })
    token = jwt.encode(payload ,SECRET_KEY , algorithm=ALGORITHM)              # chuyển hóa token 
    return token