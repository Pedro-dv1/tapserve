from django.db import migrations


def seed_plans(apps, schema_editor):
    plan = apps.get_model("billing", "Plan")
    for code, name, cents, units, tables in [
        ("ESSENTIAL", "Essencial", 15990, 5, 50),
        ("PRO", "Pro", 22990, 10, 80),
        ("INTERNAL_TEST", "Homologação interna", 100, 1, 80),
    ]:
        plan.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "monthly_cents": cents,
                "unit_limit": units,
                "table_limit": tables,
                "internal_test": code == "INTERNAL_TEST",
            },
        )


class Migration(migrations.Migration):
    dependencies = [("billing", "0001_initial")]
    operations = [migrations.RunPython(seed_plans, migrations.RunPython.noop)]
