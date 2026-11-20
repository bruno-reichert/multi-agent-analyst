from src.config import get_strategist_model, get_grader_model

def test_engines():
    print("Testing Gemini Strategist...")
    gemini = get_strategist_model()
    res_gemini = gemini.invoke("Reply with exactly: Gemini OK")
    content = res_gemini.content
    text = content[0]["text"] if isinstance(content, list) else content
    print(f"Gemini response: {text.strip()}")
    
    print("\nTesting Groq Grader...")
    groq = get_grader_model()
    res_groq = groq.invoke("Reply with exactly: Groq OK")
    print(f"Groq response: {res_groq.content.strip()}")

    print("\n🏁 Both engines fired cleanly! Ready for Phase 2.")

if __name__ == "__main__":
    test_engines()