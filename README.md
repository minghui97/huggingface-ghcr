# Publish a tested GPT-2 container

Pushes to main and manual runs build the image, test a local CPU service and publish the tested image to GHCR by commit SHA. Pull requests run a build check without publication. The CI smoke test uses an ephemeral study key, checks unauthorized requests, rejects invalid input and exercises the token budget and event counters.

To run the image locally, set STUDY_KEY to a fresh random value and use `docker run --rm --read-only --tmpfs /tmp -e STUDY_KEY -p 127.0.0.1:8000:8000 IMAGE`. Use the bearer key with POST /generate and GET /stats. GET /version/gpt2 returns revision 2. The temporary SQLite counters reset on restart.

This educational fork uses [GPT-2](https://huggingface.co/openai-community/gpt2) for generated text. Keep it isolated. The course dependencies are historical. See [model license](GPT2-LICENSE) and the upstream [service license](LICENSE).
