export const analyzeUserActivity = async (userId) => {
  const response = await fetch('http://localhost:5000/api/user/analyze', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      user_id: userId,
    }),
  });
  const result = await response.json();
  console.log(result);
  return result
  // The 'result' object contains the anomaly score, alerts, etc.
};

export const initUser = async(userId, docs) => {
  const response = await fetch('http://localhost:5000/api/user/init', {
    method: "POST", 
    headers: {
      'Content-Type': 'application/json'
    }, 
    body: JSON.stringify({user_id: userId, documents: docs})
  })
  return await response.json();
}
