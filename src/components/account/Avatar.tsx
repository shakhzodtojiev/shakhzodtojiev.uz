/** Shows the first letter of the name when there is no picture. */
export function Avatar({ name, src, alt = "" }: { name: string; src: string | null; alt?: string }) {
  if (src) return <img className="avatar" src={src} width={512} height={512} alt={alt} />;
  return (
    <span className="avatar" aria-hidden="true">
      {[...name.trim()][0]?.toUpperCase()}
    </span>
  );
}
