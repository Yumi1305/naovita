import requests
import random
import time
import numpy as np

class PublicGoogleDocsMonitor:
    def __init__(self):
        self.sessions = 0
        self.last_content = ""
        self.last_time = time.perf_counter()

    def fetch_document_content(self, doc_id):
        url = f"https://docs.google.com/document/d/{doc_id}/export?format=txt"
        
        try: 
            response = requests.get(url)
            if response.status_code == 200:
                return response.text.strip('\ufeff')
            else:
                return ""  
        except:
            return ""
    
    def analyze(self, doc_id):
        content = self.fetch_document_content(doc_id)

        chars_changed = len(content) - len(self.last_content)
        total_words = len(content.split()) if content else 0 

        current_time = time.perf_counter()
        elapsed_time = current_time - self.last_time
        self.last_time = time.perf_counter()

        
        self.last_content = content
        self.sessions += 1
        
        return {
            'content preview': content[:200] if content else "", 
            'total_chars': len(content), 
            'total_words': total_words,
            'chars_changed': chars_changed, 
            'total_time': elapsed_time,
            'session': self.sessions
        }

test = PublicGoogleDocsMonitor()

print(test.analyze('1CJKS2sLf_ocwvBOsxMTCRuFSYMMblQOWDMx37TRznDk'))