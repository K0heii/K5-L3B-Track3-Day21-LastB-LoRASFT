# Mask audit · A-0002 · decision 3/4

Người dùng: Lo lx-0260 bi tre, doi sang xe khac phu hop giup toi.

## Phần được tính loss (37 / 1194 token)

```text
<tool_call>
{"name": "assign_vehicle", "arguments": {"shipment_id": "LX-0260", "vehicle_id": "XL-89"}}
</tool_call><|im_end|>
```

## Phần bị loại khỏi loss (trích)

```text
"customer_id": "C-002", "origin_hub": "CT1", "dest_city": "Cần Thơ", "status": "in_transit", "cold_chain": 0, "weight_kg": 1800, "promised_date": "2027-03-13", "vehicle_id": "XL-90"}
</tool_response><|im_end|>
<|im_start|>assistant
<tool_call>
{"name": "find_vehicles", "arguments": {"hub": "CT1", "vehicle_type": "truck", "min_capacity_kg": 1800}}
</tool_call><|im_end|>
<|im_start|>user
<tool_response>
[{"vehicle_id": "XL-89", "type": "truck", "capacity_kg": 3000}, {"vehicle_id": "XL-87", "type": "truck", "capacity_kg": 5000}]
</tool_response><|im_end|>
<|im_start|>assistant
<think>

</think>


```

| Kiểm tra | Kết quả |
|---|---|
| Tool result có bị tính loss không | False |
| Prompt lúc inference là prefix của text training | True |
| Số token supervised theo mode | {'decision': 37, 'all-assistant': 106, 'everything': 1194} |
| Render cả trajectory: số lượt có prefix đúng | 1/4 |

## Nhận xét của bạn

Ở mode `decision`, chỉ 37 / 1194 token (3.1%) mang loss: đúng một lệnh `<tool_call>` gọi `assign_vehicle` cùng `<|im_end|>`; system prompt, luật, schema tool, câu của người dùng, các lượt tool-call trước và mọi `<tool_response>` đều là context. Tool result bị loại vì đó là lời của thế giới (database trả về), không phải lời của model: nếu train lên nó, model học cách tự bịa observation thay vì chờ tool trả về. Với mode `everything` (1194 / 1194 token, 100%), phần lớn gradient đi vào việc thuộc lòng system prompt và schema dài ~1000 token, còn quyết định thật sự chỉ chiếm 3%, nên tín hiệu học bị pha loãng và model bị dạy sinh cả `tool_response`. Prompt lúc inference là prefix của text train (True), nhưng nếu render cả trajectory thành một dòng thì chỉ 1/4 lượt còn đúng prefix (chat template của Qwen3 bỏ khối `<think>` ở các lượt assistant trước), vì vậy mỗi quyết định phải là một dòng riêng.
