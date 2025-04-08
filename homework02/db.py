"""Creating and filling news table in SQLite database"""

import gc
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from scraputils import get_news

Base = declarative_base()
engine = create_engine("sqlite:///news.db")
session = sessionmaker(bind=engine)


# pylint: disable=too-few-public-methods
class News(Base):
    """News table"""

    __tablename__ = "news"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author = Column(String)
    url = Column(String)
    complexity = Column(String)
    habr_id = Column(String)
    label = Column(String)


Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    newslist = get_news("https://habr.com/ru/articles/", 16)

    s = session()

    try:
        for news in newslist:
            exist = s.query(News).filter(News.url == news["link"]).first()
            if not exist:
                new = News(
                    title=news["title"],
                    author=news["author"],
                    url=news["link"],
                    complexity=news["complexity"],
                    habr_id=news["id"],
                )
                s.add(new)

        s.commit()
        print(f"Успешно! Всего новостей в БД: {s.query(News).count()}")

    except Exception as e:  # pylint: disable=broad-exception-caught
        s.rollback()
        print(f"Ошибка: {e}")

    finally:
        s.close()
        gc.collect()
