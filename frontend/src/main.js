fetch("http://127.0.0.1:8000/api/health").then(r=>r.json()).then(data=>document.querySelector("#root").textContent=data.application)
