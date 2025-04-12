"""Creating and filling news table in SQLite database"""

import gc
from typing import Any

from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from scraputils import get_news

Base: Any = declarative_base()  # type: ignore[assignment]
engine = create_engine("sqlite:///news.db")
session = sessionmaker(bind=engine)


class News(Base):  # type: ignore[valid-type,misc]
    """News table"""

    __tablename__ = "news"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author = Column(String)
    url = Column(String)
    complexity = Column(String)
    habr_id = Column(String)
    label = Column(String)


if __name__ == "__main__":
    newslist = get_news("https://habr.com/ru/articles/", 16)

    s = session()

    try:
        for news in newslist:
            new = News(
                title=news["title"],
                author=news["author"],
                url=news["url"],
                complexity=news["complexity"],
                habr_id=news["id"],
            )
            s.add(new)

        s.commit()

    except Exception as e:  # pylint: disable=broad-exception-caught
        s.rollback()
        print(f"Ошибка: {e}")

    finally:
        s.close()
        gc.collect()

Base.metadata.create_all(bind=engine)
