from transformers import MT5ForConditionalGeneration, T5Tokenizer
import torch

# Load model and tokenizer
model_name = "csebuetnlp/mT5_multilingual_XLSum"
tokenizer = T5Tokenizer.from_pretrained(model_name, use_fast=False)
model = MT5ForConditionalGeneration.from_pretrained(model_name)

def chunk_text(text, max_len=512):
    return [text[i:i+max_len] for i in range(0, len(text), max_len)]

def summarize_text(text):
    print("🟡 summarize_text called with input length:", len(text))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)

    input_text = "resumir: " + text  # 👈 Spanish prefix for the model
    input_ids = tokenizer.encode(input_text, return_tensors="pt", max_length=512, truncation=True).to(device)

    output_ids = model.generate(
        input_ids,
        max_length=120,
        min_length=30,
        length_penalty=2.0,
        num_beams=4,
        early_stopping=True
    )

    summary = tokenizer.decode(output_ids[0], skip_special_tokens=True)
    return summary



# ✅ Required for app.py
generate_summary = summarize_text
