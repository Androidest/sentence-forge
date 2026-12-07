import webview

from app.utils.paths import PATH_ICONS, PATH_SPLASH

class DesktopApp:

    def start_window(self):
        self.window = webview.create_window(
            "Sentence Forge",
            html=self.load_splash_hmtl(),
            width=1200, height=800,
            text_select=True,
        )
    
        webview.start(
            func=self.start_service, 
            icon=str(PATH_ICONS/"icon-64.ico"),
        )

    def load_splash_hmtl(self):
        splash_html = open(PATH_SPLASH, encoding="utf-8").read()
        # import base64
        # icon = base64.b64encode(open(PATH_ICONS/"icon-no-bg.png", "rb").read()).decode()
        # splash_html = splash_html.replace("__LOGO_SRC__", f"data:image/png;base64,{icon}")
        return splash_html

    def start_service(self):
        from app.ui.ui_service import UIService
        self.service = UIService(debug=False)
        self.service.launch(
            url="127.0.0.1",
            port=7878,
            share=False,
            inbrowser=False,          # Don't open the browser
            prevent_thread_lock=True, # Run launch in a background thread without blocking the main thread
        )

        self.wait_for_service_ready(self.service.get_local_url())
        self.window.load_url(self.service.get_local_url())
    
    def wait_for_service_ready(self, target_url: str):
        import time
        import requests

        for _ in range(150):
            try:
                if requests.get(target_url, timeout=1).ok:
                    break
            except Exception:
                time.sleep(0.2)
        else:
            self.window.load_html("<h1>Loading Timeout</h1>")
            return

    def close(self):
        self.service.close()

if __name__ == "__main__":
    app = DesktopApp()
    app.start_window()
    app.close()

    import os
    os._exit(0)