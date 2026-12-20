from huggingface_hub import snapshot_download

model_id = "Qwen/Qwen2.5-3B-Instruct"

local_path = "llm/models/Qwen2.5-3B-Instruct"

print("Downloading Qwen model from Hugging Face...")

snapshot_download(
    repo_id=model_id,
    local_dir=local_path
)

print("MODEL DOWNLOADED SUCCESSFULLY!")
print("Saved at:", local_path)
