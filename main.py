import io
from flask import Flask,request,render_template_string,send_file
from PIL import Image
from rembg import remove

app=Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Image Background Remover</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; }
        .spinner {
            border: 4px solid rgba(0, 0, 0, 0.1);
            width: 36px;
            height: 36px;
            border-radius: 50%;
            border-left-color: #09f;
            animation: spin 1s ease infinite;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body class="bg-gray-100 text-gray-800 flex items-center justify-center min-h-screen">
    <div class="container mx-auto p-4 md:p-8 max-w-4xl">
        <div class="bg-white rounded-2xl shadow-xl p-8 md:p-12">
            <div class="text-center mb-8">
                <h1 class="text-3xl md:text-4xl font-bold text-gray-900">Image Segmentation Tool</h1>
                <p class="text-gray-600 mt-2">Upload an image to remove its background.</p>
            </div>

            <!-- Upload Form -->
            <form id="upload-form" class="mb-8 text-center">
                <label for="file-upload" class="cursor-pointer inline-block bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg transition-transform transform hover:scale-105">
                    Select an Image
                </label>
                <input id="file-upload" type="file" name="file" class="hidden" accept="image/*">
            </form>

            <!-- Loading Spinner -->
            <div id="loading" class="hidden flex justify-center items-center my-8">
                <div class="spinner"></div>
                <p class="ml-4 text-gray-600">Processing image...</p>
            </div>

            <!-- Results Display -->
            <div id="result" class="hidden grid grid-cols-1 md:grid-cols-2 gap-8 text-center">
                <div>
                    <h2 class="text-xl font-semibold mb-4">Original Image</h2>
                    <div class="bg-gray-200 p-2 rounded-lg">
                        <img id="original-image" src="#" alt="Original" class="max-w-full h-auto mx-auto rounded-md shadow-md">
                    </div>
                </div>
                <div>
                    <h2 class="text-xl font-semibold mb-4">Segmented Image</h2>
                    <div class="bg-gray-200 p-2 rounded-lg">
                        <img id="processed-image" src="#" alt="Processed" class="max-w-full h-auto mx-auto rounded-md shadow-md bg-white" style="background-image: url('data:image/svg+xml,%3Csvg width=\'20\' height=\'20\' viewBox=\'0 0 20 20\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cpath d=\'M0 0h10v10H0z\' fill=\'%23ccc\'/%3E%3Cpath d=\'M10 10h10v10H10z\' fill=\'%23ccc\'/%3E%3C/svg%3E');">
                    </div>
                    <a id="download-link" href="#" download="segmented_image.png" class="mt-6 inline-block bg-green-500 hover:bg-green-600 text-white font-bold py-3 px-6 rounded-lg transition-transform transform hover:scale-105">
                        Download Image
                    </a>
                </div>
            </div>
        </div>
    </div>

    <script>
        const uploadForm = document.getElementById('upload-form');
        const fileInput = document.getElementById('file-upload');
        const loadingDiv = document.getElementById('loading');
        const resultDiv = document.getElementById('result');
        const originalImage = document.getElementById('original-image');
        const processedImage = document.getElementById('processed-image');
        const downloadLink = document.getElementById('download-link');

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length > 0) {
                const file = fileInput.files[0];
                const formData = new FormData();
                formData.append('file', file);

                // Show loading spinner and hide previous results
                loadingDiv.classList.remove('hidden');
                resultDiv.classList.add('hidden');
                
                // Display original image preview
                const reader = new FileReader();
                reader.onload = (e) => {
                    originalImage.src = e.target.result;
                };
                reader.readAsDataURL(file);

                // Send image to the server for processing
                fetch('/upload', {
                    method: 'POST',
                    body: formData
                })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.blob();
                })
                .then(blob => {
                    // Create a URL for the processed image blob
                    const imageUrl = URL.createObjectURL(blob);
                    processedImage.src = imageUrl;
                    downloadLink.href = imageUrl;

                    // Hide loading and show results
                    loadingDiv.classList.add('hidden');
                    resultDiv.classList.remove('hidden');
                })
                .catch(error => {
                    console.error('Error:', error);
                    loadingDiv.classList.add('hidden');
                    alert('An error occurred while processing the image.');
                });
            }
        });
    </script>
</body>
</html>
"""

@app.route('/',methods=['GET'])
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/upload',methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'No file part',400
    file = request.files['file']
    if file.filename == '':
        return 'No selected file',400
    
    
    if file:
        input_bytes=file.read()
        output_bytes=remove(input_bytes)
        
        return send_file(io.BytesIO(output_bytes),mimetype='image/png',as_attachment=True,download_name='segmented_image.png')
    
    return 'Something went wrong',500

if __name__ == '__main__':
    app.run(debug=True,port=5000)

