import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
import time

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# model = client.models.generate_content(
#     model="gemini-2.5-flash", config={"response_mime_type": "application/json"}
# )
OUTPUT_DIR = "out_json_gemini"
INPUT_DIR = "./second_invoices_out"
MODEL_ID = "gemini-2.5-flash"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def process_file(file_path, output_path):
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            original_data = json.load(f)
        except json.JSONDecodeError:
            print(f"Ignore {file_path}")
            return
    prompt = f"""
    Tôi có một object JSON. Hãy modify nó theo yêu cầu sau:
    - [YÊU CẦU 1: Chỉnh sửa sao cho dễ đọc]
    - [YÊU CẦU 2: Chỉnh sửa sao cho dễ truy cập]
    
    Đây là dữ liệu gốc:
    {json.dumps(original_data, ensure_ascii=False)}
    """
    try:
        print(f"Gemini loading: {os.path.basename(file_path)}...")
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            # Đây là cách mới để ép AI trả về chuẩn JSON, không lải nhải văn bản thừa
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2, # Hạ nhiệt độ xuống thấp để dữ liệu trả về ổn định, không bịaa
            )
        )
        modified_data = json.loads(response.text)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(modified_data, f, ensure_ascii=False, indent=4)

        print(f"✅ Đã xuất thành công: {os.path.basename(output_path)}")
            
        print(f"✅ Đã xong: {os.path.basename(output_path)}")
    except Exception as e:
        print(f"Error {e}")
        
def main():
    files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.json')]
    if not files:
        print(f"Thư mục {INPUT_DIR} đang trống, bro ném file vào đi đã!")
        return

    print(f"🚀 Bắt đầu chiến {len(files)} file...")
    
    for filename in files:
        in_path = os.path.join(INPUT_DIR, filename)
        out_path = os.path.join(OUTPUT_DIR, filename)
        
        process_file(in_path, out_path)
        
        # Sleep khoảng 2-3 giây để tránh dính Rate Limit (Giới hạn request) của API miễn phí
        time.sleep(3) 

if __name__ == "__main__":
    main()