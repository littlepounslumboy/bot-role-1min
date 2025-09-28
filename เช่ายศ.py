import discord
from discord.ext import commands
from discord.ui import View, Button
import asyncio
from datetime import datetime, timedelta

# ================== ตั้งค่า Bot ==================
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

GUILD_ID = 1420368738686861337  # ใส่ Server ID ของคุณ
ROLE_ID = 1421583568265543791   # ใส่ Role ID ของคุณ
COOLDOWN_HOURS = 10  # เวลารอปุ่มถัดไป

# ================== เก็บ cooldown ของผู้ใช้ ==================
user_cooldowns = {}

# ================== View + Button ==================
class RoleButton(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="รับยศ 1 นาที", style=discord.ButtonStyle.green, custom_id="unique_role_button")
    async def button_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user
        now = datetime.now()

        # ตรวจ cooldown
        if user.id in user_cooldowns and now < user_cooldowns[user.id]:
            remaining = user_cooldowns[user.id] - now
            hours, remainder = divmod(int(remaining.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            await interaction.response.send_message(
                f"คุณต้องรออีก {hours} ชั่วโมง {minutes} นาที {seconds} วินาที ก่อนกดใหม่",
                ephemeral=True
            )
            return

        # รับ role
        role = interaction.guild.get_role(ROLE_ID)
        await user.add_roles(role)

        # ตั้ง cooldown
        user_cooldowns[user.id] = now + timedelta(hours=COOLDOWN_HOURS)

        # ส่ง embed แบบ ephemeral (เฉพาะคนกดปุ่ม)
        embed = discord.Embed(
            title="คุณได้รับยศแล้ว!",
            description="เวลายศที่เหลือ: 01:00",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

        # ดึง message เพื่ออัปเดต countdown
        message = await interaction.original_response()

        # สร้าง task นับถอยหลัง
        asyncio.create_task(self.countdown(user, role, message))

    # ================== นับถอยหลังแบบ real-time ==================
    async def countdown(self, user, role, message):
        end_time = datetime.now() + timedelta(minutes=1)
        while True:
            remaining = end_time - datetime.now()
            if remaining.total_seconds() <= 0:
                break
            minutes, seconds = divmod(int(remaining.total_seconds()), 60)
            embed = discord.Embed(
                title="คุณได้รับยศแล้ว!",
                description=f"เวลายศที่เหลือ: {minutes:02d}:{seconds:02d}",
                color=discord.Color.green()
            )
            await message.edit(embed=embed)
            await asyncio.sleep(1)

        # เอา role ออก
        await user.remove_roles(role)
        embed = discord.Embed(
            title="เวลายศหมดแล้ว!",
            description="เวลายศหมดแล้ว!",
            color=discord.Color.red()
        )
        await message.edit(embed=embed)
        try:
            await user.send("เวลายศของคุณหมดแล้ว!")
        except:
            pass  # ป้องกัน error ถ้า DM ปิด

# ================== คำสั่งส่ง embed + button ==================
@bot.command()
async def send_embed(ctx):
    embed = discord.Embed(
        title="รับยศชั่วคราว",
        description="กดปุ่มด้านล่างเพื่อรับยศเป็นเวลา 1 นาที",
        color=discord.Color.blue()
    )
    view = RoleButton()
    await ctx.send(embed=embed, view=view)

# ================== รัน Bot ==================
bot.run("")
