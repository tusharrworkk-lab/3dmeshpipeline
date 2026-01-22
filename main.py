import sys
import argparse
from pipeline import ProductPipeline
from dotenv import load_dotenv

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="3D Product Marketing Pipeline")
    parser.add_argument("description", type=str, help="Description of the product to create")
    args = parser.parse_args()

    print("🚀 Starting the 3D Product Marketing Pipeline...")
    pipeline = ProductPipeline()
    
    results = pipeline.run_full_pipeline(args.description)
    
    if results:
        print("\n" + "="*50)
        print("🎉 PIPELINE EXECUTION SUCCESSFUL!")
        print("="*50)
        print(f"🖼️  Product Image:  {results['image']}")
        print(f"📦 3D Mesh (GLB): {results['mesh']}")
        print(f"🎬 Photoshoot:    {results['shoot']}")
        print(f"\n💡 Marketing Insights:\n{results['insights']}")
        print("="*50)
    else:
        print("\n❌ Pipeline execution failed. Please check your API keys and logs.")

if __name__ == "__main__":
    main()
