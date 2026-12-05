# Learning Resource Recommender

A small Streamlit application for students who want a starting point for a
technical topic. It uses TF-IDF and cosine similarity to rank a curated
catalog of learning resources. An optional YouTube Data API integration
retrieves tutorials and ranks their titles and descriptions the same way.

## Run locally

Requires Python 3.11 or 3.12.

```sh
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell uses .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the URL printed by Streamlit. Enter **Python data analysis** to see
matching links. Try **SQL** for a different topic, then search for an unrelated
term to see the empty state. A key is optional. Set the environment variable
`YOUTUBE_API_KEY` before starting Streamlit to enable video results. Keep the
key on the server and supply it through the hosting platform's environment
settings if you deploy the app.

## Checks

```sh
python -m unittest -v
```

The catalog is intentionally small and covers primarily software topics.
Matching is lexical and can miss synonyms. YouTube availability and results
depend on the configured API quota and service availability.

## Container deployment

```sh
docker build -t learning-recommender .
docker run --rm -p 127.0.0.1:8501:8501 learning-recommender
```

The container listens on port 8501 and exposes its health check at
`/_stcore/health`. For a public deployment, configure your host to terminate
HTTPS and forward WebSocket connections to the container. Supply an optional
`YOUTUBE_API_KEY` through the host's secret settings. Successful YouTube
queries are cached for ten minutes per process. The curated catalog also works
when the key is absent or YouTube is unavailable.

The verification workflow runs the test suite, builds the container, and
checks the service health endpoint. To check the optional live integration,
provide a YouTube API key in the host's environment and submit a supported
topic such as Python lists. Verify that the video results appear alongside
the curated links.
