# sanskrit-llm

Setup
1. Create and activate a venv (Python 3.12), then: pip install -r requirements.txt
2. Put your key in .env as ANTHROPIC_API_KEY=...
3. Sutra data is not in this repo (no license found upstream). Download ashtadhyayi-sutras.json from
   gitlab.com/vedavaapi/apps/ashtadhyayi into data/raw/ashtadhyayi/
4. Vidyut linguistic data: python -c "import vidyut; vidyut.download_data('data/raw/vidyut-latest')"

Run an eval: python src/run_eval.py eval/test_cases_hard2.json --tools --repeat=5
