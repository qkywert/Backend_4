from src.models.address import Address
from src.schema.address import AddressCreate, AddressResponse, AddressUpdate


class AddressMapper:
    @staticmethod
    def to_entity(dto: AddressCreate) -> Address:
        return Address(
            country=dto.country,
            city=dto.city,
            street=dto.street,
        )

    @staticmethod
    def apply_updates(instance: Address, dto: AddressUpdate) -> Address:
        if dto.country is not None:
            instance.country = dto.country
        if dto.city is not None:
            instance.city = dto.city
        if dto.street is not None:
            instance.street = dto.street
        return instance

    @staticmethod
    def to_dto(instance: Address) -> AddressResponse:
        return AddressResponse.model_validate(instance)
