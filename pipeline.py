import os
import time
import requests
import base64
import google.generativeai as genai
from PIL import Image
import config
from dotenv import load_dotenv

# Optional imports for photoshoot stage
try:
    import trimesh
    import pyrender
    import numpy as np
    RENDER_AVAILABLE = True
except ImportError:
    RENDER_AVAILABLE = False

load_dotenv()

genai.configure(api_key=config.GOOGLE_API_KEY)

class ProductPipeline:
    def __init__(self):
        # Updated Meshy API endpoint as per user instructions
        self.meshy_url = "https://api.meshy.ai/openapi/v1/image-to-3d"
        self.headers = {
            "Authorization": f"Bearer {config.MESHY_API_KEY}",
            "Content-Type": "application/json"
        }

    def stage_1_generate_image(self, product_description: str):
        """Stage 1: Gemini -> Create Image"""
        print(f"--- Stage 1: Generating image for: {product_description} ---")
        
        llm = genai.GenerativeModel("gemini-1.5-flash")
        prompt_refiner = llm.generate_content(
            f"Convert this product description into a high-quality prompt for an image generator. "
            f"Focus on a single product, centered, white background, studio lighting. "
            f"Description: {product_description}"
        )
        refined_prompt = prompt_refiner.text.strip()
        print(f"Refined Prompt: {refined_prompt}")

        image_path = os.path.join(config.IMAGE_DIR, "product.png")
        
        # Placeholder for Imagen 3 implementation
        # response = imagen.generate_images(prompt=refined_prompt)
        # response.images[0].save(image_path)
        
        # For now, we expect 'product.png' to exist or we use a sample
        if not os.path.exists(image_path):
            print("Note: Imagen 3 API integration required for real image generation. Using/Expecting 'product.png'.")
            # Create a simple placeholder image if it doesn't exist
            placeholder = Image.new('RGB', (512, 512), color=(255, 255, 255))
            placeholder.save(image_path)
            
        return image_path

    def stage_2_create_3d_mesh(self, image_path: str):
        """Stage 2: 3D Mesh Creation using Meshy.ai (Base64 approach)"""
        print("--- Stage 2: Creating 3D Mesh ---")
        
        # Convert image to base64 Data URI
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        
        data_uri = f"data:image/png;base64,{encoded_string}"
        
        payload = {
            "image_url": data_uri,
            "enable_pbr": True,
            "should_remesh": True,
            "should_texture": True,
            "save_pre_remeshed_model": True
        }
        
        response = requests.post(self.meshy_url, headers=self.headers, json=payload)
        response_data = response.json()
        
        if "result" not in response_data:
            raise Exception(f"Meshy API Error: {response_data}")
            
        task_id = response_data.get("result")
        print(f"Meshy Task ID: {task_id}")
        
        # Poll for completion
        mesh_url = None
        while True:
            status_response = requests.get(f"{self.meshy_url}/{task_id}", headers=self.headers)
            status_data = status_response.json()
            status = status_data.get("status")
            
            if status == "SUCCEEDED":
                mesh_url = status_data.get("model_urls").get("glb") # Get GLB URL
                break
            elif status == "FAILED":
                raise Exception(f"3D Mesh Generation Failed: {status_data.get('task_error')}")
            
            print(f"Mesh Processing Status: {status} (Progress: {status_data.get('progress')}%)")
            time.sleep(15)
            
        mesh_path = os.path.join(config.MESH_DIR, "product.glb")
        mesh_data = requests.get(mesh_url).content
        with open(mesh_path, "wb") as f:
            f.write(mesh_data)
            
        print(f"Mesh saved to {mesh_path}")
        return mesh_path

    def stage_3_photoshoot(self, mesh_path: str):
        """Stage 3: Using 3D mesh to create photoshoot render"""
        print("--- Stage 3: Virtual Photoshoot ---")
        shoot_path = os.path.join(config.SHOOT_DIR, "photoshoot_render.png")
        
        if not RENDER_AVAILABLE:
            print("Rendering libraries (trimesh/pyrender) not found. Simulating render...")
            # Fallback to a copy or placeholder
            return mesh_path # In a real flow, you'd render this

        try:
            # Load mesh
            mesh = trimesh.load(mesh_path)
            scene = pyrender.Scene(ambient_light=[0.5, 0.5, 0.5])
            
            # Add mesh to scene
            if isinstance(mesh, trimesh.Scene):
                for m in mesh.geometry.values():
                    scene.add(pyrender.Mesh.from_trimesh(m))
            else:
                scene.add(pyrender.Mesh.from_trimesh(mesh))

            # Add Camera
            camera = pyrender.PerspectiveCamera(yfov=np.pi / 3.0)
            camera_pose = np.array([
                [1, 0, 0, 0],
                [0, 1, 0, 0],
                [0, 0, 1, 2],
                [0, 0, 0, 1]
            ])
            scene.add(camera, pose=camera_pose)

            # Add Light
            light = pyrender.DirectionalLight(color=[1.0, 1.0, 1.0], intensity=2.0)
            scene.add(light, pose=camera_pose)

            # Render
            r = pyrender.OffscreenRenderer(640, 480)
            color, _ = r.render(scene)
            
            img = Image.fromarray(color)
            img.save(shoot_path)
            print(f"Photoshoot render saved to {shoot_path}")
            return shoot_path
            
        except Exception as e:
            print(f"Rendering failed: {e}. Falling back to placeholder.")
            # Create a simple 'render' placeholder
            placeholder = Image.new('RGB', (640, 480), color=(200, 200, 200))
            placeholder.save(shoot_path)
            return shoot_path

    def stage_4_marketing_insights(self, photoshoot_path: str):
        """Stage 4: Product insights for marketing based on the photoshoot"""
        print("--- Stage 4: Marketing Insights ---")
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        img = Image.open(photoshoot_path)
        
        response = model.generate_content([
            "Analyze this product photoshoot and provide: "
            "1. Best marketing channel (Instagram/LinkedIn/etc) "
            "2. Target Audience persona "
            "3. 3 High-converting ad headlines "
            "4. A short product description.",
            img
        ])
        
        insights = response.text
        print(f"Marketing Insights:\n{insights}")
        return insights

    def run_full_pipeline(self, description: str):
        try:
            image_path = self.stage_1_generate_image(description)
            mesh_path = self.stage_2_create_3d_mesh(image_path)
            shoot_path = self.stage_3_photoshoot(mesh_path)
            insights = self.stage_4_marketing_insights(shoot_path)
            
            print("\nPipeline Complete!")
            return {
                "image": image_path,
                "mesh": mesh_path,
                "shoot": shoot_path,
                "insights": insights
            }
        except Exception as e:
            print(f"Pipeline failed: {e}")
            return None
