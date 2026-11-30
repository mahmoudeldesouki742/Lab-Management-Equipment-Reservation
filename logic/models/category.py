from logic.exceptions import ValidationError
class Category:
    def __init__(
        self,
        category_id,
        name,
        description=None,
        
    ):

        if not name or not str(name).strip():
            raise ValidationError("Category name is required.")


        self.category_id=category_id
        self.name=str(name).strip()
        self.description=description

    @classmethod
    def from_dict(cls, row):
        """Create a Category object from a dictionary or database row."""
        return cls(**dict(row))
        
    def to_dict(self):
        """Convert the Category object into a dictionary."""
        return dict(self.__dict__)
        
    def __str__(self):
        return self.name