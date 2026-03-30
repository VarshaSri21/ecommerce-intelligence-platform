from pyspark.sql.types import (
    StringType,
    StructField,
    StructType,
)


event_schema = StructType(
    [
        StructField("event_time", StringType(), False),
        StructField("event_type", StringType(), False),
        StructField("product_id", StringType(), False),
        StructField("category_id", StringType(), True),
        StructField("category_code", StringType(), True),
        StructField("brand", StringType(), True),
        StructField("price", StringType(), True),
        StructField("user_id", StringType(), False),
        StructField("user_session", StringType(), True),
    ]
)
