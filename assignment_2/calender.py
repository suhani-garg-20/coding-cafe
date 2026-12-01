import requests

url = "https://raw.githubusercontent.com/raghav-awasty/coding-cafe-A2-calendar/refs/heads/main/raghav-calendar.ics"


response = requests.get(url)
print(response.status_code)

if response.status_code == 200:
    with open("raghav-calendar.ics", "wb") as file:
        file.write(response.content)

