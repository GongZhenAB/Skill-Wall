from PIL import Image, ImageDraw
import pymunk
import cairosvg
import random
import math
import os
import io


class ImageProcessor:
    def __init__(self, tech_stack_widgets):
        self.tech_stack_widgets = tech_stack_widgets

    def generate_image(self, output_path, width, height, faceCenter):
        """生成图片墙"""
        canvas = Image.new("RGBA", (width, height), (255, 255, 255, 0))

        # 初始化物理空间
        space = pymunk.Space()
        space.gravity = (0, 0)

        # 初始化图标数据
        bubbles = []
        for icon_path in self.tech_stack_widgets:
            if not icon_path or not os.path.exists(icon_path):
                continue

            max_size = int(
                min(width, height) / 5 / self.tech_stack_widgets.count(icon_path)
            )
            min_size = int(max_size / 3)

            icon_size = random.randint(min_size, max_size)
            circle_size = int(icon_size * 1.2)

            try:
                png_data = cairosvg.svg2png(
                    url=icon_path, output_width=icon_size, output_height=icon_size
                )
                icon = Image.open(io.BytesIO(png_data)).convert("RGBA")
                icon = icon.resize((icon_size, icon_size), Image.Resampling.LANCZOS)

                bubble_image = Image.new(
                    "RGBA", (circle_size, circle_size), (0, 0, 0, 0)
                )
                draw = ImageDraw.Draw(bubble_image)
                draw.ellipse((0, 0, circle_size, circle_size), fill=(0, 0, 0, 0))
                icon_x = (circle_size - icon_size) // 2
                icon_y = (circle_size - icon_size) // 2
                bubble_image.paste(icon, (icon_x, icon_y), icon)

                x = random.randint(0, width - circle_size)
                y = random.randint(0, height - circle_size)

                mass = icon_size / 50.0
                radius = circle_size / 2
                moment = pymunk.moment_for_circle(mass, 0, radius)
                body = pymunk.Body(mass, moment)
                body.position = x, y
                shape = pymunk.Circle(body, radius)
                space.add(body, shape)

                bubbles.append({"icon": bubble_image, "body": body, "radius": radius})
            except Exception as e:
                print(f"错误：处理图标 {icon_path} 时发生异常：{e}")
                continue

        for _ in range(300):
            for bubble in bubbles:
                center_x, center_y = width / 2, height / 2
                dx = center_x - bubble["body"].position.x
                dy = center_y - bubble["body"].position.y
                distance = math.sqrt(dx**2 + dy**2)
                force_magnitude = bubble["body"].mass * 500 / (distance + 1)
                fx = force_magnitude * dx / distance
                fy = force_magnitude * dy / distance
                bubble["body"].apply_force_at_local_point((fx, fy))
            space.step(1 / 50.0)

        for bubble in bubbles:
            x, y = bubble["body"].position
            x = int(x - bubble["radius"])
            y = int(y - bubble["radius"])

            # 面向中心
            if faceCenter:
                center_x, center_y = width / 2, height / 2
                dx = center_x - (x + bubble["radius"])
                dy = center_y - (y + bubble["radius"])
                angle = math.degrees(math.atan2(dy, dx))
                rotated_icon = bubble["icon"].rotate(
                    angle, resample=Image.Resampling.BICUBIC, expand=True
                )
                canvas.paste(rotated_icon, (x, y), rotated_icon)
            else:
                canvas.paste(bubble["icon"], (x, y), bubble["icon"])

        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # 保存生成的图片
        canvas.save(output_path)
        print(f"图片已生成: {output_path}")
