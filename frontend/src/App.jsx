import { useEffect, useState } from 'react';
import './App.css';
import { analyzeUserActivity, initUser } from './api';

function App() {
  const [userData, setUserData] = useState(null);
  const [document_ids, setDocumentIds] = useState([]);
  const [newDocLink, setNewDocLink] = useState("");
  const userId = 'testing_user';

  useEffect(() => {
    setDocumentIds([
      { doc_id: '1CJKS2sLf_ocwvBOsxMTCRuFSYMMblQOWDMx37TRznDk', doc_name: 'Doc 1' },
      { doc_id: '1VVE7JsXYMzM7CX2fKCB6I8YdhrRzO9D7bYrF6aWIML8', doc_name: 'Doc 2' }, 
      { doc_id: '1gYs4-6ecfBY7rGoGGSMBkdobA7tNdxpf8PdY29l2EY8', doc_name: 'Doc 3' },
      { doc_id: '10CLZO_XP4bqxRKu8cES0h2pFQ__AdD3eG2InKe5oCXo', doc_name: 'Doc 4' },
      { doc_id: '1tvS7dZOtcupk8ptFC2IXaakyphL5aaccqOEGAQwQtLc', doc_name: 'Doc 5' },
      { doc_id: '1rCdKEmoTHOcfdr6HDip2bNZUyhPfeUWSXouG2seYKNM', doc_name: 'Doc 6' },
      { doc_id: '1ZEut_AYlRueoZU1laqc41tUh0kkKBhX4NMRw80DzEdg', doc_name: 'Doc 7' },
      { doc_id: '1OYltCc5VekBu6ptoT-mcgw9mbwIPhdqM1e86DISEAjA', doc_name: 'Doc 8' },
      { doc_id: '19-0JomuX3lxv-8OolZe82mBpk9vYwYye9Ka936aVZvc', doc_name: 'Doc 9' },
      { doc_id: '1JvbhZusQPZKU2gpFe7azWVkCatAlNzESw8bBhu8nvC8', doc_name: 'Doc 10' },

    ]);
  }, []);

  useEffect(() => {
    const set_up = async () => {
      if (document_ids.length > 0) {
        try {
          await initUser(userId, document_ids);
          let analysis = await analyzeUserActivity(userId);
          setUserData(analysis);
        } catch {
          console.log('error error error');
        }
      }
    };
    set_up();
  }, [document_ids]);

  const extractDocId = (link) => {
    const match = link.match(/[-\w]{25,}/);
    return match ? match[0] : null;
  };

  const handleAddDoc = () => {
    const docId = extractDocId(newDocLink);
    if (!docId) {
      alert("Invalid Google Docs link");
      return;
    }
    setDocumentIds((prev) => [
      ...prev,
      { doc_id: docId, doc_name: `Doc ${prev.length + 1}` }
    ]);
    setNewDocLink("");
  };

  if (!userData) {
    return <div>loading...</div>;
  }

  return (
    <>
      <h1>Google Docs Anomaly Detector</h1>
      <section>
        <div className="connectors">
          <h3>Currently Monitoring</h3>
          <h4>Must add at least 10 documents to begin anomaly detection</h4>

          <div>
            {userData['document_details'].map((el, index) => {
              let l = `https://docs.google.com/document/d/${el['doc_id']}/edit?tab=t.0`;
              return (
                <div key={el.doc_id} className="doc_card">
                  <h4>{index + 1}</h4>
                  <a href={l} target="_blank" rel="noreferrer">
                    document link
                  </a>
                </div>
              );
            })}
          </div>

          <div className="add-container">
            <input
              type="text"
              placeholder="Paste Google Docs link..."
              value={newDocLink}
              onChange={(e) => setNewDocLink(e.target.value)}
            />
            <button className="add-btn" onClick={handleAddDoc}>
              add
            </button>
          </div>
        </div>

        <div className="alerts">
          <h3>Alerts</h3>
          <div>
            {userData['alerts'] &&
              userData['alerts'].map((el, i) => {
                let severity = "severe"
                if(el.toLowerCase().includes('severe')){severity = "severe"}
                else if (el.toLowerCase().includes('mild')){severity="mild"}
                else {severity="good"}
                
                return (
                  <div key={i} className={`alert-item ${severity}`}>
                    {el}
                  </div>
                );
              })}
          </div>
        </div>
      </section>
    </>
  );
}

export default App;
