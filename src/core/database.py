from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from core.settings import settings


# Async DB mühərriki — PostgreSQL ilə birbaşa bağlantı pool-unu idarə edir
# url: bağlanacaq DB ünvanı (postgresql+asyncpg://...)
# echo: True olduqda bütün SQL sorğuları terminal-a yazılır (debug üçün)
engine = create_async_engine(
    url=settings.url,
    echo=settings.DEBUG,
    pool_size=5,          # eyni anda saxlanılan bağlantı sayı
    max_overflow=10,      # pool doldusa əlavə açıla biləcək bağlantı
    pool_timeout=30,      # boş bağlantı gözləmə vaxtı (saniyə)
    pool_recycle=1800,    # bağlantını neçə saniyədən sonra yenilə (30 dəq)
    pool_pre_ping=True,   # bağlantını işlətməzdən əvvəl sağ olduğunu yoxla
)

# Session factory — hər endpoint çağırıldıqda buradan yeni session yaradılır
# bind: yuxarıda yaratdığımız engine-ə bağlayır
# class_=AsyncSession: yaradılan session-ların tipi
# expire_on_commit=False: commit sonrası obyektlər "expired" olmur,
# async-da lazy load işləmədiyi üçün bu mütləq lazımdır
# autoflush — session-a yeni sorğu göndərməzdən əvvəl gözləyən dəyişiklikləri avtomatik olaraq DB-ə göndərir (amma commit etmir). # type: ignore

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise