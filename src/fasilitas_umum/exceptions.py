"""Error khusus project, supaya penyebab masalah langsung terbaca."""


class DatasetError(Exception):
    """Induk semua error yang berkaitan dengan dataset."""


class DatasetNotFoundError(DatasetError):
    """File dataset tidak ada di folder data mentah."""


class SchemaMismatchError(DatasetError):
    """Kolom atau tipe data tidak sesuai dengan skema."""
