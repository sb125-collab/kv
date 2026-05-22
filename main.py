from flask import Flask, request, jsonify
import status as s
import logging

app = Flask(__name__)

def catchException(f):
    def new_f(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return s.INTERNAL, str(e)
    return new_f

@catchException
def find(key):
    with open("data.txt", 'r') as f:
        while 1:
            line = f.readline()
            if (line == ''):
                return s.NOT_FOUND, "key not found"
            k, v = line.split()
            if k == key: return s.SUCCESS, v

@catchException
def insert(key, value):
    with open("data.txt", 'a') as f:
        f.write('\n')
        f.write(f"{key} {value}")
    return s.SUCCESS, value

@app.route('/get/<key>', methods=['GET'])
def get(key):
    status, result = find(key)
    if status == s.SUCCESS:
        return jsonify({"success": "true", "key": key, "value": result})
    elif status  == s.NOT_FOUND:
        return jsonify({"success": "false", "message": "key not found"})
    logging.error(f"req: {request} message: {result}")
    return jsonify({"success": "false", "message": "internal error"})

@app.route('/put/<key>/<value>', methods=['POST'])
def put(key, value):
    status, result = find(key)
    if status == s.SUCCESS:
        return jsonify({"success": "false", "message": "key already exists"})
    elif status == s.INTERNAL:
        logging.error(f"req: {request} message: {result}")
        return jsonify({"success": "false", "message": "internal error"})
    
    # write the value
    status, result = insert(key, value)
    if status == s.SUCCESS:
        return jsonify({"success": "true", "key": key, "value": value})
    else:
        logging.error(f"req: {request} message: {result}")
        return jsonify({"success": "false", "message": "internal error"}) 

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)