项目X
├── 文档
│   ├── 方案.docx
│   ├── 需求.txt
│   └── 报告.pdf
├── 图片
│   ├── 图片1.jpg
│   ├── 图片2.png
│   └──  截图.gif
├── 视频
│   ├── 演示视频.mp4
│   └──  会议录像.avi
└── 资料
    ├── 客户资料.xlsx
    └──  市场调研.pdf



首先确保没有其他服务在运行，然后启动HTTP服务：
pkill -f http_server.py || true

python3 service/http_server.py

sleep 3 && curl http://localhost:8080/


再测试一下学生API接口：
curl http://localhost:8080/api/students