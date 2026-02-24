from env import load_env
from gemini import init_client
from workers import run_multiple

if __name__ == "__main__":
    api_key = load_env()
    init_client(api_key)

    urls = [
        'https://www.youtube.com/watch?v=IZb_PCbEnZw',
        'https://www.youtube.com/watch?v=s-KTR1Q2hUo',
        'https://www.youtube.com/watch?v=CD403Qa5QTQ',
        'https://www.youtube.com/watch?v=ybEGi7-Lfbk'
    ]

    run_multiple(urls, debug=True)
