import requests
import time
import numpy as np
from ml.anomaly_detection import AnomalyDetector
from google_docs_connector import PublicGoogleDocsMonitor

class MultiDocTypingSystem:
  def __init__(self, user_id = 'default_user'):
    self.user_id = user_id
    self.anomaly_detector = AnomalyDetector()
    self.sessions = []
    self.documents = {}

  def add_session(self, doc_id):
    self.documents[doc_id] = {
      'name':len(self.sessions) + 1, 
      'monitor': PublicGoogleDocsMonitor()
    }

  def analyze_all_documents(self):
    all_doc_analyses = []
    for doc_id, doc_info in self.documents.items():
      doc_analysis = doc_info['monitor'].analyze(doc_id)

      doc_analysis["doc_id"] = doc_id
      doc_analysis["name"] = doc_info["name"]
      
      all_doc_analyses.append(doc_analysis)
    
    return all_doc_analyses
  
  def combine_features(self, all_doc_analyses):
    if not all_doc_analyses:
      return None

    total_words = sum([doc['total_words'] for doc in all_doc_analyses])
    # total_chars_changed = sum([doc['chars_changed'] for doc in all_doc_analyses])
    total_time = sum([doc['total_time'] for doc in all_doc_analyses])

    if total_time > 0:
      wpm = total_words / total_time * 60
      pause_avg = 0.5
      correction_rate = 0.05
    else:
      wpm = 0
      pause_avg = 2.0
      correction_rate = 0
    
    wpm = min(wpm, 90) 

    features = np.array([wpm/100, pause_avg / 3, correction_rate])

    return features
  
  def run_analysis(self):
    all_doc_analyses = self.analyze_all_documents()

    if not all_doc_analyses:
      return 'error: No docs to analyze'
    
    features = self.combine_features(all_doc_analyses)

    if not features.any:
      return "combine features failed"

    sequence = np.repeat(features.reshape(-1,1), 10, axis=0)

    anomaly = self.anomaly_detector.add_session(sequence)

    if self.anomaly_detector.sessions == 10:
      print("baseline calculated")
    
    alerts = []
    if anomaly > 0.75:
      alerts.append('Severe anomaly detected. Contact profressional help for further concerns.')
    elif anomaly > 0.45:
      alerts.append('Mild anomaly detected. Consider taking a break.')
    else:
      alerts.append('No outstanding concerns. Keep up the good work!')
    
    active_docs = [doc for doc in all_doc_analyses if doc['chars_changed'] > 0]
    now = time.localtime()
    formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", now)
    
    results = {
      'timestamp': formatted_time, 
      'session_number': self.anomaly_detector.sessions, 
      'total_documents': len(self.documents), 
      'anomaly_score': anomaly, 
      'alerts': alerts, 
      'document_details': [
              {'name': doc['name'],
               'id': doc['doc_id'],
                'words': doc['total_words'],
                'changes': doc['chars_changed'],
                'preview': doc['content preview']}
                for doc in active_docs], 
      'is_trained': self.anomaly_detector.is_trained
    }
    return results

test = MultiDocTypingSystem()
test.add_session('1CJKS2sLf_ocwvBOsxMTCRuFSYMMblQOWDMx37TRznDk')
test.add_session('1VVE7JsXYMzM7CX2fKCB6I8YdhrRzO9D7bYrF6aWIML8')
print(test.run_analysis())

    
