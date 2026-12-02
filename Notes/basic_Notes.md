## Topic1

BaseModel: BaseModel is a built-in class provided by the pydantic library. It helps you define, validate, organize and convert data into a standard structure.
class Student:
def **init**(self, name, age, cgpa):
self.name = name
self.age = age
self.cgpa = cgpa
Now, create a student object:
student = Student("John", 25, 3.75)

print(student.name)
print(student.age)
print(student.cgpa)

Output:
John
25
3.75
Everything works perfectly.

But what happens if someone provides incorrect information?
student = Student("John", "Hello", "Excellent")print(student.age)print(student.cgpa)

Output:
Hello
Excellent

Python accepts this information even though it is incorrect for our intended data structure.
To prevent this, you would normally need to write your own validation code.

This is where BaseModel becomes useful.

3. Creating a class with BaseModel
   from pydantic import BaseModelclass Student(BaseModel): name: str age: int cgpa: float

Notice that we did not write an **init**() method.

Pydantic's BaseModel provides the initialization and validation functionality for us.

Let's understand every line.
Code Meaning
from pydantic import BaseModel Import the BaseModel class
class Student(BaseModel): Create a class that inherits BaseModel
name: str Name must be a string
age: int Age must be an integer
cgpa: float CGPA must be a floating-point number

Now create an object:
student = Student( name="John", age=25, cgpa=3.75)print(student)

Output:
name='John' age=25 cgpa=3.75

But now, if you provide incorrect information:
student = Student( name="John", age="Hello", cgpa="Excellent")

Pydantic raises a ValidationError.
Pydantic BaseModel class
Field Provided value Result
Name "John" Valid
Age "Hello" Invalid
CGPA "Excellent" Invalid

ValidationError — object creation fails.

## Topic2

re stands for Regular Expression. It is a built-in Python module used to search, match, extract and replace specific patterns in text.
Example: Extract a price from text

import re
text = "Apple iPad is available for $399.99"
price = re.search(r"\$\d+|.|d+",text)
print(price.group())

Outpt: $399.99
re.search() finds the information, and group() retrieves the information you want from the Match object.

## Topic3

The ScannerAgent class acts as an AI-powered product deal finder and validator.

- Fetches RSS data: Collects product deals from RSS feeds.
- Connects to OpenAI: Initializes the OpenAI client using the API key.
- Selects products: Uses AI to identify up to five products with clearly stated prices in US dollars.
- Validates deals: Checks whether the product URL and price evidence exist in the original RSS data, and filters out invalid or duplicate deals.
- Returns results: Returns the accepted products as a structured DealSelection object.
- Provides sample mode: Allows you to test the application without calling OpenAI or fetching RSS feeds.

The ScannerAgent class initializes an OpenAi client reference and an RSS fetching function to collect and analyze product deals. It also initializes an empty dictionary(sources) to store original product information and an empty list(warnings) to record any problems encountered during the scanning process.

## Topic4

first self.client takes OpenAi Api key from env file , Load the API key from the .env file, then check api key exists, Import the OpenAI class, Initialize the OpenAI client, return the client.

Step 1: Check whether the client already exists.
if self.client is None:
Initially, self.client is None.
Step 2: Load the API key from the .env file.
load_dotenv(Path(**file**).resolve().parent / ".env")
The API key is loaded into the environment variables, not into self.client.
Step 3: Check whether the API key exists.
if not os.getenv("OPENAI_API_KEY", "").strip(): raise RuntimeError(...)
If the API key is missing, it raises an error.
Step 4: Import the OpenAI class.
from openai import OpenAI
Step 5: Initialize the OpenAI client.
self.client = OpenAI(timeout=60, max_retries=0)

OpenAI() automatically retrieves the API key from the environment, creates a client object, and stores it in self.client.

Step 6: Return the client.
return self.client

max_retries=0 means that if an OpenAI API request fails, the client will not automatically try again.

## Topic5
