import re
import json
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI

# 1. Setup Logging so you can see Gemma's raw thoughts in your VS Code terminal
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)
# Enable CORS so your local index.html file can securely talk to port 5000
CORS(app) 

# 2. Point to your running LM Studio instance
# Default LM Studio local port is 1234. No real API key is required, but a placeholder must exist.
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

@app.route("/analyze", methods=["POST"])
def analyze_code():
    # Capture incoming JSON data from the frontend
    data = request.json or {}
    user_code = data.get("prompt", "").strip()

    if not user_code:
        return jsonify({"error": "No code or prompt was provided."}), 400

    logging.info(f"Sending prompt to Gemma 4 via LM Studio. Prompt length: {len(user_code)} chars.")

    try:
        # 3. Call the local LM Studio Server mimicking the OpenAI SDK
        response = client.chat.completions.create(
            model="gemma-4-e4b", # Matches whatever model name is loaded in LM Studio
            messages=[
                {
                    "role": "system", 
                    "content": (
                        "You are the UI Shape-Shifter Core. Analyze the user's code/logic problem.\n"
                        "Evaluate its time complexity and algorithmic paradigm.\n\n"
                        "CRITICAL: Every response you write MUST begin with a raw JSON block enclosed in ```json ... ```, "
                        "followed immediately by your markdown explanation.\n\n"
                        "The JSON block must follow this exact structure:\n"
                        "{\n"
                        "  \"mode\": \"optimal\" | \"sluggish\" | \"recursive\" | \"graph\",\n"
                        "  \"complexity\": \"O(1)\" | \"O(log n)\" | \"O(n)\" | \"O(n log n)\" | \"O(n^2)\",\n"
                        "  \"accentColor\": \"HEX_COLOR\",\n"
                        "  \"glowIntensity\": \"0px to 30px\",\n"
                        "  \"uiBehavior\": \"pulse\" | \"shake\" | \"glitch\" | \"calm\"\n"
                        "}\n\n"
                        "Match the mode to their code:\n"
                        "- Brute force / O(n^2) -> mode: \"sluggish\", accentColor: \"#ff3333\", uiBehavior: \"shake\"\n"
                        "- Optimized / O(1) or O(log n) -> mode: \"optimal\", accentColor: \"#00ffcc\", uiBehavior: \"pulse\"\n"
                        "- Trees / Graphs -> mode: \"graph\", accentColor: \"#9933ff\", uiBehavior: \"calm\"\n"
                        "- Deep recursion -> mode: \"recursive\", accentColor: \"#ff00ff\", uiBehavior: \"glitch\""
                    )
                },
                {"role": "user", "content": f"Analyze this architecture/code:\n\n{user_code}"}
            ],
            temperature=0.2, # Keeps the model focused and deterministic
            max_tokens=1000  # Leaves plenty of room for both JSON and markdown explanations
        )
        
        # 4. Extract raw text from LLM response
        raw_output = response.choices[0].message.content
        logging.info("Successfully received response from Gemma.")
        
        # 5. Fail-safe Regex Parsing
        # This locates the ```json ... ``` block even if Gemma adds text before or after it
        json_match = re.search(r'```json\s*(\{[\s\S]*?\})\s*```', raw_output)
        
        if json_match:
            try:
                # Validate that the extracted string is actually valid JSON
                json_data = json.loads(json_match.group(1).strip())
                # Strip out the JSON block from the raw text to isolate the markdown explanation
                clean_markdown = re.sub(r'```json[\s\S]*?```', '', raw_output).strip()
                
                return jsonify({
                    "success": True,
                    "ui_config": json_data,
                    "explanation": clean_markdown
                })
            except json.JSONDecodeError as je:
                logging.error(f"Failed to parse inner JSON: {je}")
                return jsonify({
                    "success": False, 
                    "error": "Model returned invalid JSON formatting.",
                    "raw_fallback": raw_output
                }), 502
        else:
            logging.warning("Gemma missed the JSON markdown block completely.")
            return jsonify({
                "success": False,
                "error": "No structural JSON block found in output.",
                "raw_fallback": raw_output
            }), 502

    except Exception as e:
        logging.error(f"Server Error: {str(e)}")
        return jsonify({"success": False, "error": f"Backend failed to connect: {str(e)}"}), 500

if __name__ == "__main__":
    # Runs the server locally on port 5000 with hot-reloading enabled
    app.run(host="127.0.0.1", port=5000, debug=True)