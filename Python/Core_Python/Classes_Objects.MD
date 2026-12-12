## Classes

```py
class LLMTracker:
    total_models = 0
    global_tokens = 0
    def __init__(self, model_name, input_tokens, output_tokens):
        self.model_name = model_name
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens

        LLMTracker.total_models += 1
        LLMTracker.global_tokens += self.input_tokens + self.output_tokens

    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    def get_details(self):
        return {
            "model_name": self.model_name,
            "total_tokens": self.total_tokens()
        }
        

agent1 = LLMTracker("Claude", 1200, 300)
agent2 = LLMTracker("GPT", 900, 500)
agent3 = LLMTracker("Gemini", 2000, 1000)
print(agent1.get_details())
print(agent2.get_details())
print(agent3.get_details())

print(LLMTracker.total_models)
print(LLMTracker.global_tokens)

## Output
PS C:\Users\kusum\OneDrive\Desktop\Anand\2026\Testing_Project> python .\test.py
{'model_name': 'Claude', 'total_tokens': 1500}
{'model_name': 'GPT', 'total_tokens': 1400}
{'model_name': 'Gemini', 'total_tokens': 3000}
3
5900
```