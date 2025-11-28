"""
时间处理工具类
"""
from datetime import datetime, time, date, timedelta


class TimeUtil:
    """时间处理工具类"""

    @staticmethod
    def calculate_duration(start_time: time, end_time: time, log_date: date) -> float:
        """
        计算时长（小时）

        Args:
            start_time: 开始时间
            end_time: 结束时间
            log_date: 日期

        Returns:
            时长（小时）
        """
        start_dt = datetime.combine(log_date, start_time)
        end_dt = datetime.combine(log_date, end_time)

        # 如果结束时间小于等于开始时间，认为跨天
        if end_dt <= start_dt:
            end_dt += timedelta(days=1)

        duration = (end_dt - start_dt).total_seconds() / 3600
        return round(duration, 2)

    @staticmethod
    def parse_time_string(time_str: str) -> time:
        """
        解析时间字符串 (HH:MM)

        Args:
            time_str: 时间字符串，格式 HH:MM

        Returns:
            time 对象

        Raises:
            ValueError: 格式错误
        """
        try:
            return datetime.strptime(time_str, "%H:%M").time()
        except ValueError:
            raise ValueError("时间格式错误，请使用 HH:MM 格式")

    @staticmethod
    def format_time(t: time) -> str:
        """
        格式化时间对象为字符串

        Args:
            t: time 对象

        Returns:
            格式化的时间字符串 HH:MM
        """
        return t.strftime("%H:%M")
