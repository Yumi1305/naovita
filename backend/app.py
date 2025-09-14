# app.py
from flask import Flask, jsonify, request
from flask_cors import CORS
from integrated_system import MultiDocTypingSystem

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"])

# Store systems for different users
user_systems = {}

@app.route('/api/user/init', methods=['POST'])
def init_user():
    """Initialize user with multiple documents"""
    data = request.json
    user_id = data.get('user_id', 'default_user')
    doc_list = data.get('documents', [])  # List of {doc_id, doc_name}
    
    # Create system for user
    system = MultiDocTypingSystem(user_id)
    
    # Add all documents
    for doc in doc_list:
        system.add_session(doc['doc_id'])
    
    user_systems[user_id] = system
    
    return jsonify({
        'success': True,
        'user_id': user_id,
        'documents_added': len(doc_list)
    })

@app.route('/api/user/analyze', methods=['POST'])
def analyze_user():
    """Run analysis across all user's documents"""
    data = request.json
    user_id = data.get('user_id', 'default_user')
    
    if user_id not in user_systems:
        return jsonify({'error': 'User not initialized'}), 400
    
    result = user_systems[user_id].run_analysis()
    return jsonify(result)

@app.route('/api/user/add-doc', methods=['POST'])
def add_document():
    """Add a new document to existing user"""
    data = request.json
    user_id = data.get('user_id', 'default_user')
    doc_id = data.get('doc_id')
    doc_name = data.get('doc_name')
    
    if user_id not in user_systems:
        user_systems[user_id] = MultiDocTypingSystem(user_id)
    
    user_systems[user_id].add_session(doc_id)
    
    return jsonify({
        'success': True,
        'total_docs': len(user_systems[user_id].documents)
    })

@app.route('/api/user/summary/<user_id>')
def get_user_summary(user_id):
    """Get user's document summary and trends"""
    if user_id not in user_systems:
        return jsonify({'error': 'User not found'}), 404
    
    system = user_systems[user_id]
    
    return jsonify({
        'documents': system.get_document_summary(),
        'trends': system.get_trend_analysis(),
        'total_sessions': len(system.session_history)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)