from django.db import migrations

PLANS = (
    ("INITIAL", "Inicial", 15990, 1, 60),
    ("COMMERCIAL", "Comercial", 22990, 5, 250),
    ("PROFESSIONAL", "Profissional", 44990, 15, 825),
)


def seed(apps, schema_editor):
    plan = apps.get_model("billing", "Plan")
    for code, name, monthly_cents, unit_limit, table_limit in PLANS:
        plan.objects.using(schema_editor.connection.alias).get_or_create(
            code=code,
            defaults={
                "name": name,
                "monthly_cents": monthly_cents,
                "unit_limit": unit_limit,
                "table_limit": table_limit,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("billing", "0007_alter_subscription_status")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
