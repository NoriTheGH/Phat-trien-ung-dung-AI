import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

data = [
    ("Cần giao gấp hỏa tốc trong ngày hôm nay, đơn hàng VIP giá trị cao", "High"),
    ("Đơn hàng khẩn cấp, giao ngay lập tức cho khách hàng doanh nghiệp", "High"),
    ("Urgent express delivery needed today, high value VIP electronics order", "High"),
    ("Khách VIP đặt 10 laptop, yêu cầu giao gấp trước 17h hôm nay", "High"),
    ("Linh kiện máy chủ bị hỏng cần thay thế khẩn cấp ngay lập tức", "High"),
    ("Emergency medical supplies order, immediate priority shipping required", "High"),
    ("Đơn hàng sự kiện khai trương ngày mai, giao hỏa tốc ngay", "High"),
    ("Critical server hardware replacement, rush overnight shipping VIP", "High"),
    ("Giao gấp đơn hàng quà tặng đối tác lớn trong 2 giờ", "High"),
    ("Urgent order for broken production machine parts, need asap", "High"),
    ("Khách hàng ưu tiên cao đặt đơn số lượng lớn cần xử lý ngay", "High"),
    ("High priority express shipment for premium corporate client", "High"),
    ("Đặt mua bàn phím và chuột giao hàng tiêu chuẩn trong 3 ngày", "Medium"),
    ("Đơn hàng quần áo thời trang giao bình thường trong tuần này", "Medium"),
    ("Standard shipping for office chairs and desk accessories this week", "Medium"),
    ("Mua sách giáo trình và đồ dùng học tập giao trong 2 đến 4 ngày", "Medium"),
    ("Regular order for kitchen appliances, normal delivery schedule", "Medium"),
    ("Đơn hàng mỹ phẩm và chăm sóc da giao giờ hành chính", "Medium"),
    ("Order home decor items with standard delivery within 5 days", "Medium"),
    ("Đặt mua giày thể thao và balo giao bình thường cuối tuần", "Medium"),
    ("Normal priority order for computer monitor and cables", "Medium"),
    ("Mua đồ gia dụng nhà bếp giao trong khoảng 3 ngày tới", "Medium"),
    ("Standard order for headphones and phone case, regular delivery", "Medium"),
    ("Đơn hàng thực phẩm khô giao tiêu chuẩn theo lịch trình", "Medium"),
    ("Phụ kiện nhỏ ốp lưng điện thoại không gấp giao lúc nào cũng được", "Low"),
    ("Hàng đặt trước tháng sau mới cần giao, không vội", "Low"),
    ("Low priority bulk stationery restock, no rush anytime next month", "Low"),
    ("Mua móc khóa và sticker trang trí, giao tiết kiệm không cần gấp", "Low"),
    ("Pre-order collectible figure, flexible shipping date no hurry", "Low"),
    ("Vật tư văn phòng dự phòng kho, giao chậm tiết kiệm phí", "Low"),
    ("Economy shipping for small cables and adapters, not urgent", "Low"),
    ("Đơn hàng mua thêm để dành, khi nào tiện đường thì giao", "Low"),
    ("No rush order for notebooks and pens, cheapest delivery option", "Low"),
    ("Đặt trước sản phẩm khuyến mãi, không gấp nhận trong 2 tuần", "Low"),
    ("Cheap accessories order, standard economy mail is fine", "Low"),
    ("Đồ trang trí nhỏ lẻ không cần gấp, giao hàng tiết kiệm", "Low"),
]

texts = [item[0] for item in data]
labels = [item[1] for item in data]

pipeline = Pipeline(
    [
        ("vectorizer", TfidfVectorizer(lowercase=True, strip_accents="unicode", ngram_range=(1, 2))),
        ("classifier", LogisticRegression(max_iter=1000)),
    ]
)

pipeline.fit(texts, labels)
joblib.dump(pipeline, "model.pkl")
print("Model saved to model.pkl successfully.")