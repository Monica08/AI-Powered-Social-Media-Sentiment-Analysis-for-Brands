document.addEventListener('DOMContentLoaded', function() {
    const queryForm = document.getElementById('queryForm');
    const resultDiv = document.getElementById('result');
    const sentimentChart = document.getElementById('sentimentChart');

    queryForm.addEventListener('submit', async function(event) {
        event.preventDefault();
        const query = document.getElementById('query').value;

        // Clear previous results
        resultDiv.innerHTML = '<p>Loading results...</p>';
        sentimentChart.style.display = 'none';

        // Submit query to the server
        try {
            const response = await fetch('/submit_query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Network response was not ok');
            }

            const result = await response.json();
            console.log('Query submitted:', result);

            // Display the result
            resultDiv.innerHTML = `
                <h2>Sentiment Analysis Result</h2>
                <p>Positive Tweets: <strong>${result.positive_count}</strong></p>
                <p>Negative Tweets: <strong>${result.negative_count}</strong></p>
                <p>Neutral Tweets: <strong>${result.neutral_count}</strong></p>
            `;

            // Display the chart
            sentimentChart.src = `data:image/png;base64,${result.chart}`;
            sentimentChart.style.display = 'block';

        } catch (error) {
            resultDiv.innerHTML = `<p style="color: red;">Error: ${error.message}</p>`;
        }

        // Clear the input
        document.getElementById('query').value = '';
    });
});