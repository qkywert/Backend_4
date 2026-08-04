from datetime import date

from src.models.client import Client
from src.schema.client import ClientCreate, ClientResponse, ClientUpdate


class ClientMapper:
    @staticmethod
    def to_entity(dto: ClientCreate, registration_date: date) -> Client:
        return Client(
            client_name=dto.client_name,
            client_surname=dto.client_surname,
            birthday=dto.birthday,
            gender=dto.gender,
            registration_date=registration_date,
            address_id=dto.address_id,
        )

    @staticmethod
    def apply_updates(instance: Client, dto: ClientUpdate) -> Client:
        if dto.client_name is not None:
            instance.client_name = dto.client_name
        if dto.client_surname is not None:
            instance.client_surname = dto.client_surname
        if dto.birthday is not None:
            instance.birthday = dto.birthday
        if dto.gender is not None:
            instance.gender = dto.gender
        if dto.address_id is not None:
            instance.address_id = dto.address_id
        return instance

    @staticmethod
    def to_dto(instance: Client) -> ClientResponse:
        return ClientResponse.model_validate(instance)
