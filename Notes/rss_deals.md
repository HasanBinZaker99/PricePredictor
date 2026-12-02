## Topic1

parse_qsl() is a built-in Python function from the urllib.parse module. It converts a URL query string into a list of tuples containing key-value pairs.

## Topic2

urlencode(query) is a Python function that converts a list of key-value tuples (or a dictionary) into a URL query string.

It comes from the urllib.parse module.

1. Simple example
   from urllib.parse import urlencodequery = [ ("id", "123"), ("category", "electronics"), ("price", "500")]result = urlencode(query)print(result)

Output:
id=123&category=electronics&price=500

## Topic 3

clean_deal_url(raw_url)

Purpose:

- Validates whether the URL belongs to DealNews.
- Removes unnecessary tracking parameters.
- Helps identify duplicate product links.

1. Split the URL

parts = urlsplit(str(raw_url).strip())

- str(): Converts the input into a string.
- strip(): Removes leading and trailing whitespace.
- urlsplit(): Splits the URL into scheme, netloc, path, query,
  and fragment.

Example:
https://www.dealnews.com/ipad?id=123&iref=rss&utm_source=email#details

parts.scheme = "https"
parts.hostname = "www.dealnews.com"
parts.netloc = "www.dealnews.com"
parts.path = "/ipad"
parts.query = "id=123&iref=rss&utm_source=email"
parts.fragment = "details"

2. Validate the URL

- Only allows http and https protocols.
- Only allows dealnews.com and www.dealnews.com.
- Rejects URLs containing non-empty usernames or passwords.
- Raises ValueError if any condition fails.

3. Remove tracking parameters

query = [
(key, value)
for key, value in parse_qsl(parts.query)
if key != "iref" and not key.startswith("utm_")
]

parse_qsl(): Converts the query string into a list of tuples.

Input:
[
("id", "123"),
("iref", "rss"),
("utm_source", "email")
]

Conditions:

- key != "iref": Excludes the iref parameter.
- not key.startswith("utm*"): Excludes keys starting with utm*.
- Both conditions must be True to keep a tuple.

Output:
[("id", "123")]

4. Rebuild the URL

return urlunsplit((
parts.scheme,
parts.netloc.lower(),
parts.path,
urlencode(query),
""
))

- netloc.lower(): Converts the network location to lowercase.
- urlencode(): Converts tuples back into a query string.
  Example: [("id", "123")] → "id=123"
- "": Removes the fragment.
- urlunsplit(): Combines all components into a complete URL.

Final output:
https://www.dealnews.com/ipad?id=123

5. Real-life example

Three URLs referring to the same product:

https://dealnews.com/ipad?id=123&utm_source=facebook
https://dealnews.com/ipad?id=123&utm_source=email
https://dealnews.com/ipad?id=123&iref=rss

After cleaning, all three become:

https://dealnews.com/ipad?id=123

Benefit:
Makes duplicate detection easier and maintains consistent URLs
in the AI Price Predictor project.

Limitation:
Does not verify whether the webpage exists or its price is correct.
