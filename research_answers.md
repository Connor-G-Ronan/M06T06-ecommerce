# Research Answers

## 1. Python `requests` Module
The `requests` module is an elegant and simple HTTP library for Python, designed to be human-friendly. It allows developers to send HTTP/1.1 requests (GET, POST, PUT, DELETE) extremely easily without manually adding query strings to URLs or form-encoding POST data. You use it by importing `requests`, then calling `requests.get('https://api.example.com')`. It returns a Response object containing the server's reply, status code, and content. It is widely used for interacting with RESTful APIs, scraping websites, and automating web interactions.

## 2. JSON vs XML Data Formats
**JSON (JavaScript Object Notation)** is a lightweight, text-based data format that uses key-value pairs.
*Advantages:*
1. Extremely fast and easy to parse.
2. Human-readable and lightweight.
3. Native support in JavaScript and most modern languages.
4. Less verbose (less overhead) than XML.
*Disadvantages:*
1. No support for comments.
2. Lacks schema validation in its basic form.
3. Limited data types (only strings, numbers, booleans, null, arrays, objects).
4. Can be dangerous if parsed using `eval()` in older JS.

**XML (eXtensible Markup Language)** is a markup language that defines rules for encoding documents in a format that is both human-readable and machine-readable.
*Advantages:*
1. Supports schema validation (XSD) for strict data checking.
2. Supports namespaces and complex data structures.
3. Can include comments.
4. Good for document markup and legacy systems.
*Disadvantages:*
1. Verbose and bulky (lots of opening/closing tags).
2. Slower to parse and process compared to JSON.
3. Complex to read and write.
4. Harder to map to modern programming language objects.

## 3. RESTful APIs
A RESTful API (Representational State Transfer) is an architectural style for designing networked applications. It relies on a stateless, client-server communication model, usually over HTTP. It works by exposing resources (like "users" or "products") via unique URLs, and using standard HTTP methods (GET to read, POST to create, PUT/PATCH to update, DELETE to remove) to manipulate those resources.
*Advantages:*
1. Highly scalable due to statelessness.
2. Flexible and can handle multiple data formats (JSON, XML).
3. Standardized and well-understood by most developers.
4. Allows front-end and back-end to be completely decoupled.
*Disadvantages:*
1. Statelessness means redundant data might be sent in every request.
2. Can suffer from over-fetching or under-fetching of data.
3. Not always the best fit for real-time applications (like chat).
4. Managing multiple endpoints can become complex as the app grows.