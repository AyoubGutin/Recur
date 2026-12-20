class EntityNotFoundError(Exception):
    """Exception raised for entities not found scenarios"""

    def __init__(self, entity_id, entity_name):
        self.message = 'Entity not found when fetching'
        self.entity = entity_name
        self.entity_id = entity_id
        super().__init__(f'{self.message} (Entities: {self.entity}: {self.entity_id})')
