import os, datetime
d=os.environ.get("EVAL_TODAY")
if d:
    class date(datetime.date):
        @classmethod
        def today(cls): return cls.fromisoformat(d)
    datetime.date=date
