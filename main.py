
from session import HttpSession

session = HttpSession()
response = session.get("http://localhost:9997/login/")
