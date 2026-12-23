import torch

# 1. تثبيت البذرة العشوائية عشان النتائج تبقى ثابتة
torch.manual_seed(42)

# 2. بناء الشبكة: 18 مدخل -> 15 نيرون (Tanh) -> 1 مخرج (Linear)
model = torch.nn.Sequential(
    torch.nn.Linear(18, 15),
    torch.nn.Tanh(),
    torch.nn.Linear(15, 1)
)

# 3. تجهيز دفعة عشوائية (4 صفوف، كل صف فيه 18 رقم)
x = torch.randn(4, 18)

# 4. تمرير الداتا جوه الشبكة
y = model(x)

# 5. طباعة شكل المخرج وعدد البراميترز
print("Output shape:", y.shape)
total_params = sum(p.numel() for p in model.parameters())
print("Total parameters:", total_params)
