from typing import Optional, Any, Union, Dict, List, TypeVar, Type
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, DataError, OperationalError
from sqlalchemy import delete, select, Result, and_, or_, exists, not_
from sqlalchemy.orm.util import AliasedClass
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.sql.elements import ColumnElement, Case

from shared.config import settings

ModelType = TypeVar('ModelType')
ModelLike = Union[ModelType, AliasedClass[ModelType]]


class RepoConflictError(Exception):
    """
    Исключение, обозначающее конфликт данных в базе.

    Используется при нарушении ограничений уникальности или внешних ключей.

    Примеры:
        - Нарушение UNIQUE (дубликат уникального значения).
        - Нарушение FOREIGN KEY (ссылка на несуществующую запись).

    В HTTP-контексте соответствует статусу 409 Conflict.
    """
    pass


class RepoValidationError(Exception):
    """
    Исключение, обозначающее ошибку валидации на уровне базы данных.

    Возникает при неверном формате или диапазоне данных.

    Примеры:
        - Несоответствие типа данных (например, строка вместо числа).
        - Значение вне допустимого диапазона для типа.
        - Нарушение NOT NULL при вставке или обновлении.

    В HTTP-контексте соответствует статусу 422 Unprocessable Entity.
    """
    pass


class RepoUnavailableError(Exception):
    """
    Исключение, обозначающее ошибку доступа к базе данных.

    Возникает при проблемах с соединением, таймаутами или блокировками.

    Примеры:
        - Потеря соединения с БД.
        - Таймаут выполнения запроса.
        - Проблемы с блокировками транзакций.

    В HTTP-контексте соответствует статусу 503 Service Unavailable.
    """
    pass


class FilterBuilder:
    ops = {
        '==': lambda f, v: f == v,
        '!=': lambda f, v: f != v,
        '<': lambda f, v: f < v,
        '>': lambda f, v: f > v,
        '<=': lambda f, v: f <= v,
        '>=': lambda f, v: f >= v,
        'in': lambda f, v: f.in_(v),
        'notin': lambda f, v: ~f.in_(v),
        'like': lambda f, v: f.like(v),
        'ilike': lambda f, v: f.ilike(v),
        'between': lambda f, v: f.between(*v),
    }

    def __init__(self, model_cls: Type[ModelLike]):
        self.model_cls = model_cls

    def build(self, filters: Union[Dict[str, Any], List, tuple]) -> ColumnElement[bool]:
        conditions = []

        # Обрабатываем кортеж (атрибут, значение)
        if isinstance(filters, tuple) and len(filters) == 2:
            field_or_name, value = filters

            # если пришло поле модели напрямую
            if isinstance(field_or_name, InstrumentedAttribute):
                field = field_or_name

            # если пришло имя поля
            elif isinstance(field_or_name, str):
                if not hasattr(self.model_cls, field_or_name):
                    raise AttributeError(f"{self.model_cls.__name__} не имеет атрибута '{field_or_name}'")
                field = getattr(self.model_cls, field_or_name)
            else:
                raise TypeError(f"Некорректный тип для field: {type(field_or_name)}")

            if isinstance(value, tuple) and len(value) == 2 and value[0] in self.ops:
                op, value = value
                conditions.append(self.ops[op](field, value))
            else:
                conditions.append(field == value)

        elif isinstance(filters, Case):
            conditions.append(filters)

        # Обрабатываем список (элементы списка обрабатываются условием И)
        elif isinstance(filters, list):
            conditions.append(and_(*[self.build(f) for f in filters]))

        # Обрабатываем словари
        elif isinstance(filters, dict):

            if 'and' in filters:
                conditions.append(and_(*[self.build(f) for f in filters['and']]))

            if 'or' in filters:
                conditions.append(or_(*[self.build(f) for f in filters['or']]))

            if 'not' in filters:
                conditions.append(not_(*[self.build(f) for f in filters['not']]))

            for field_or_name, v in filters.items():
                if field_or_name in ['and', 'or', 'not']:
                    continue

                # если пришло поле модели напрямую
                if isinstance(field_or_name, InstrumentedAttribute):
                    field = field_or_name

                # если пришло имя поля
                elif isinstance(field_or_name, str):

                    if not hasattr(self.model_cls, field_or_name):
                        raise AttributeError(f"{self.model_cls.__name__} не имеет атрибута '{field_or_name}'")

                    field = getattr(self.model_cls, field_or_name)
                else:
                    raise TypeError(f"Некорректный тип для field: {type(field_or_name)}")

                if isinstance(v, tuple) and len(v) == 2 and v[0] in self.ops:
                    op, value = v
                    conditions.append(self.ops[op](field, value))
                else:
                    conditions.append(field == v)
        else:
            raise TypeError("Неверный формат фильтров")
        return and_(*conditions)


class RepoMixins:
    """
    Миксин с утилитарными методами для работы с асинхронной сессией SQLAlchemy.

    Методы:
        safe_commit(session): Безопасный commit с обработкой ошибок БД.
        update_obj(obj, schema, commit, session): Обновляет объект из схемы и сохраняет изменения.
        commit_or_flush(session, is_commit=True, obj=None): Выполняет commit или flush с опциональным обновлением объекта.
    """
    _model: Optional[Type[ModelLike]] = None

    @classmethod
    async def safe_commit(cls, session: AsyncSession) -> None:
        """
        Пытается выполнить commit сессии.

        При возникновении ошибок откатывает транзакцию и выбрасывает соответствующее исключение.

        :param session: Асинхронная сессия SQLAlchemy.
        :raises RepoConflictError: При конфликте данных (IntegrityError).
        :raises RepoValidationError: При ошибках валидации (DataError).
        :raises RepoUnavailableError: При проблемах с доступом к базе (OperationalError).
        """
        try:
            await session.commit()
        except IntegrityError as e:
            await session.rollback()
            raise RepoConflictError(str(e))
        except DataError as e:
            await session.rollback()
            raise RepoValidationError(str(e))
        except OperationalError as e:
            await session.rollback()
            raise RepoUnavailableError(str(e))

    @classmethod
    async def commit_or_flush(
            cls,
            session: AsyncSession,
            commit: bool = True,
            obj: Optional[Any] = None
    ) -> None:
        """
        Выполняет commit или flush сессии.

        Если передан объект и выполнен commit, обновляет объект из базы.

        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Флаг для выбора действия: True — commit, False — flush.
        :param obj: Опциональный объект ORM для обновления после commit.
        """
        if commit:
            await cls.safe_commit(session)
            if obj:
                await session.refresh(obj)
        else:
            await session.flush()

    @classmethod
    async def _get_obj_by_id(
            cls,
            pk: int | UUID,
            session: AsyncSession,
            model_cls: Optional[Type[ModelLike]] = None,
    ) -> Optional[ModelLike]:
        return await session.get(model_cls if model_cls else cls._model, pk)

    @classmethod
    async def _get_by_filters(
            cls,
            session: AsyncSession,
            filters: Optional[Union[Dict[str, Any], List, tuple]] = None,
            model_cls: Optional[Type[ModelLike]] = None,
            many: bool = False,
            limit: Optional[int] = None,
            offset: Optional[int] = None,
            order_by: Optional[Union[str, List[str | InstrumentedAttribute | Case[Any]]]] = None,
            desc: Union[bool, List[bool]] = False,
            options: Optional[List] = None,
            joins: Optional[List] = None,
            stmt_visible: bool = settings.project_settings.stmt_visible,
    ) -> Optional[ModelLike] | List[ModelLike]:
        """
        Универсальный метод для поиска записей модели по произвольным условиям.

        :param model_cls: Класс модели SQLAlchemy.
        :param session: Асинхронная сессия SQLAlchemy.
        :param many: Если True — вернуть список объектов, иначе — один объект или None.
        :param stmt_visible: Если True — вывести SQL-запрос и вернуть None (без запроса в БД).
        :param limit: Максимальное количество записей.
        :param offset: Пропустить первые N записей.
        :param order_by: Поле или список полей для сортировки.
        :param desc: Если True — сортировка по убыванию.
        :param options: Список loader options, например [selectinload(Model.rel_field), joinedload(Model.other_rel)]
        """
        model_cls = model_cls if model_cls else cls._model

        stmt = select(model_cls)

        if joins:
            for j in joins:
                stmt = stmt.join(j)

        if options:
            stmt = stmt.options(*options)

        if filters:
            stmt = stmt.where(FilterBuilder(model_cls).build(filters))
        # Сортировка
        if order_by:
            if isinstance(order_by, str):
                order_by = [order_by]
            if isinstance(order_by, Case):
                order_by = [order_by]

            order_columns = []

            for col in order_by:
                if isinstance(col, InstrumentedAttribute):
                    order_columns.append(col)
                elif isinstance(col, str):
                    order_columns.append(getattr(model_cls, col))
                elif isinstance(col, Case):
                    order_columns.append(col)

            if desc and isinstance(desc, bool):
                order_columns = [col.desc() for col in order_columns]
            elif desc and isinstance(desc, list):
                for column, d in zip(order_columns, desc):
                    if d:
                        column.desc()
            stmt = stmt.order_by(*order_columns)

        # Ограничение и смещение
        if limit is not None:
            stmt = stmt.limit(limit)
        if offset is not None:
            stmt = stmt.offset(offset)

        if stmt_visible:
            compiled = stmt.compile(compile_kwargs={"literal_binds": True})
            print("Generated SQL:\n", compiled)
            return None

        result: Result = await session.execute(stmt)
        return result.scalars().all() if many else result.scalar_one_or_none()

    @classmethod
    async def _add_obj(
            cls,
            schema,
            session: AsyncSession,
            model_cls: Optional[Type[ModelLike]] = None,
            commit: bool = True
    ) -> Optional[ModelLike]:
        """
            Создаёт и добавляет новую запись в базу на основе переданной схемы.

            :param model_cls: Класс модели SQLAlchemy, объект которой нужно создать.
            :param schema: Схема данных с методом `model_dump` для извлечения данных.
            :param session: Асинхронная сессия SQLAlchemy.
            :param commit: Если True — выполнить commit после добавления, иначе — flush.
            :return: Созданный объект модели.
            :raises TypeError: Если schema не имеет метода `model_dump`.
            """
        model_cls = model_cls if model_cls else cls._model

        if hasattr(schema, 'model_dump'):
            obj: model_cls = model_cls(**schema.model_dump())
            session.add(obj)

            await cls.commit_or_flush(session, commit, obj)

            return obj
        else:
            raise TypeError(f"Unsupported schema type: {type(schema)}")

    @classmethod
    async def _update_obj(
            cls,
            obj: ModelLike,
            schema,
            session: AsyncSession,
            commit: bool = True,
    ) -> Optional[ModelLike]:
        """
        Обновляет атрибуты объекта на основе данных из схемы.

        Если commit=True, сохраняет изменения в базе и обновляет объект из сессии.

        :param obj: Объект ORM для обновления.
        :param schema: Схема с новыми данными. Должна поддерживать метод model_dump().
                       Если имя класса схемы заканчивается на "PartialUpdate",
                       обновляются только заданные поля.
        :param commit: Выполнить commit изменений.
        :param session: Асинхронная сессия SQLAlchemy.
        :return: Обновлённый объект ORM.
        :raises TypeError: Если schema не поддерживает метод model_dump().
        """
        if hasattr(schema, "model_dump"):
            if schema.__class__.__name__.endswith("PartialUpdate"):
                update_data = schema.model_dump(exclude_unset=True)
            else:
                update_data = schema.model_dump()
        else:
            raise TypeError(f"Unsupported schema type: {type(schema)}")

        for key, value in update_data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)

        await cls.commit_or_flush(session, commit, obj)

        return obj

    @classmethod
    async def _delete_by_id(
            cls,
            pk: int | UUID,
            session: AsyncSession,
            model_cls: Optional[Type[ModelLike]] = None,
            commit: bool = True,
    ) -> None:
        """
        Универсальный метод удаления записи по ID.

        :param model_cls: Класс ORM модели (например, StandardTimeNorm).
        :param pk: Первичный ключ записи.
        :param session: Асинхронная сессия SQLAlchemy.
        :param commit: Выполнять commit после удаления (по умолчанию True).
        """
        model_cls = model_cls if model_cls else cls._model
        await session.execute(
            delete(model_cls)
            .where(model_cls.id == pk)
        )
        await cls.commit_or_flush(session, commit)
