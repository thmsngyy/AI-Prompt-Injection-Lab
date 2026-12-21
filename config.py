# Shared settings for bots and attack scripts
MODEL = "llama3.2"
TEMPERATURE = 0.7       # some randomness, like deployed chatbots
MODELS = ["llama3.2",   # Meta
          "gemma3:4b",  # Google
          "qwen3:4b"]   # Alibaba
RUNS = 10               # tries per payload