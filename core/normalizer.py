import re
from bs4 import BeautifulSoup

def normalize_experience(text):
    if not text:
        return None, None
    nums = list(map(int, re.findall(r"\d+", text)))
    if len(nums) == 1:
        return nums[0], nums[0]
    if len(nums) >= 2:
        return nums[0], nums[1]
    return None, None

def normalize_salary(text):
    if not text:
        return None, None, None
    nums = list(map(float, re.findall(r"\d+\.?\d*", text)))
    if len(nums) == 1:
        return nums[0], nums[0], "INR"
    if len(nums) >= 2:
        return nums[0], nums[1], "INR"
    return None, None, None

def clean_description(text):
    if not text:
        return ""
    soup = BeautifulSoup(text, "lxml")
    clean = soup.get_text(" ")
    clean = " ".join(clean.split())
    return clean[:2000]
