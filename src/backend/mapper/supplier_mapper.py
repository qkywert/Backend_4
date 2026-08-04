from src.models.supplier import Supplier
from src.schema.supplier import SupplierCreate, SupplierResponse, SupplierUpdate


class SupplierMapper:
    @staticmethod
    def to_entity(dto: SupplierCreate) -> Supplier:
        return Supplier(
            name=dto.name,
            phone_number=dto.phone_number,
            address_id=dto.address_id,
        )

    @staticmethod
    def apply_updates(instance: Supplier, dto: SupplierUpdate) -> Supplier:
        if dto.name is not None:
            instance.name = dto.name
        if dto.phone_number is not None:
            instance.phone_number = dto.phone_number
        if dto.address_id is not None:
            instance.address_id = dto.address_id
        return instance

    @staticmethod
    def to_dto(instance: Supplier) -> SupplierResponse:
        return SupplierResponse.model_validate(instance)
