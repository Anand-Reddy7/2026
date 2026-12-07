import requests
class Bird:
    def __init__(self):
        self.image: str=""
        self.fact: str=""

    def data(self, urls):
        response = requests.get(urls)
        response.raise_for_status()

        data = response.json()
        self.image = data["image"]
        self.fact = data["fact"]

        print(f"Image: {self.image}")
        print(f"Fact: {self.fact}")

urls = "https://some-random-api.com/animal/bird"
birds = Bird()
birds.data(urls)



